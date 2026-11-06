from pathlib import Path
from datetime import datetime, time, timedelta
import html
import numpy as np
import pandas as pd
import streamlit as st
import folium
import branca.colormap as cm
import plotly.express as px
from streamlit_folium import st_folium

st.set_page_config(page_title='Calidad del aire | Hermosillo', page_icon='🌬️', layout='wide')
DATA_PATH = Path(__file__).resolve().parent.parent / 'data' / 'processed' / 'calidad_aire_hmo_tidy.csv'

@st.cache_data(show_spinner='Cargando mediciones...')
def cargar_datos(path: str):
    df = pd.read_csv(path, parse_dates=['Time'])
    for col in ['latitude','longitude','temperature','humidity','pressure','pm2_5','pm10']:
        df[col] = pd.to_numeric(df[col], errors='coerce')
    df = df.dropna(subset=['Time','node']).sort_values('Time')
    return df

if not DATA_PATH.exists():
    st.error(f'No se encontró el CSV: {DATA_PATH}')
    st.stop()

df = cargar_datos(str(DATA_PATH))
min_dt, max_dt = df.Time.min(), df.Time.max()
st.title('Calidad del aire en Hermosillo')
st.caption('Exploración histórica de sensores ambientales · Fuente: calidad_aire_hmo_tidy.csv · Los datos no son mediciones en tiempo real')

st.sidebar.header('Filtros')
variable = st.sidebar.radio('Contaminante', ['PM2.5', 'PM10'], horizontal=True)
col_pm = 'pm2_5' if variable == 'PM2.5' else 'pm10'
include_kino = st.sidebar.checkbox('Incluir Bahía de Kino', value=False)
base = df if include_kino else df[~df.node.str.contains('Bahia Kino', case=False, na=False)]
nodos = sorted(base.node.unique().tolist())
selected = st.sidebar.multiselect('Nodos', options=nodos, default=nodos, placeholder='Selecciona nodos')
if not selected:
    st.warning('Selecciona al menos un nodo para continuar.')
    st.stop()
fecha = st.sidebar.date_input('Fecha de referencia', value=max_dt.date(), min_value=min_dt.date(), max_value=max_dt.date())
hora = st.sidebar.slider('Hora de referencia', min_value=0, max_value=23, value=max_dt.hour, format='%02d:00')
referencia = pd.Timestamp(datetime.combine(fecha, time(hour=hora)))
if referencia > max_dt:
    referencia = max_dt
ventana = st.sidebar.selectbox('Antigüedad máxima de lectura', ['24 horas', '72 horas', '7 días', 'Sin límite'], index=0)
limites = {'24 horas':pd.Timedelta(hours=24), '72 horas':pd.Timedelta(hours=72), '7 días':pd.Timedelta(days=7), 'Sin límite':None}
periodo = st.sidebar.selectbox('Resolución de la serie temporal', ['Diaria','Semanal','Mensual'], index=0)

seleccion = base[base.node.isin(selected)]
historico = seleccion[seleccion.Time <= referencia]
if historico.empty:
    st.info('No existen mediciones para los nodos y la fecha seleccionados.')
    st.stop()

# Una observación por nodo: última medición disponible hasta el instante seleccionado.
ultimos = historico.groupby('node', sort=False).tail(1).copy()
ultimos['horas_antiguedad'] = (referencia - ultimos.Time).dt.total_seconds() / 3600
limite = limites[ventana]
if limite is not None:
    ultimos = ultimos[referencia - ultimos.Time <= limite]
ultimos = ultimos.dropna(subset=['latitude','longitude',col_pm])
ultimos = ultimos[ultimos.latitude.between(-90,90) & ultimos.longitude.between(-180,180)]

st.subheader('01 · ¿Dónde se registran las partículas?')
st.markdown(f'**Corte:** {referencia:%d/%m/%Y %H:%M} · **Variable:** {variable} · **Vigencia máxima:** {ventana}')
a,b,c,d = st.columns(4)
a.metric(f'{variable} · media de últimas lecturas', f'{ultimos[col_pm].mean():.2f}' if not ultimos.empty else '—')
b.metric('Nodos con lectura vigente', f'{len(ultimos)} / {len(selected)}')
c.metric(f'{variable} · máximo', f'{ultimos[col_pm].max():.2f}' if not ultimos.empty else '—')
d.metric('Última lectura disponible', f'{ultimos.Time.max():%d/%m/%Y %H:%M}' if not ultimos.empty else '—')
st.caption('Los indicadores del mapa usan una lectura por nodo, no promedios diarios. La unidad de concentración debe confirmarse con la documentación de los sensores.')

if ultimos.empty:
    st.warning('No hay lecturas dentro del intervalo de vigencia seleccionado. Amplía el límite de antigüedad o cambia la fecha.')
else:
    centro = [float(ultimos.latitude.median()), float(ultimos.longitude.median())]
    mapa = folium.Map(location=centro, zoom_start=12, tiles='OpenStreetMap', control_scale=True)
    vmin, vmax = float(ultimos[col_pm].min()), float(ultimos[col_pm].max())
    if vmin == vmax:
        vmin, vmax = max(0,vmin-1), vmax+1
    escala = cm.LinearColormap(['#2a9d8f','#e9c46a','#f4a261','#d62828'],vmin=vmin,vmax=vmax,caption=f'{variable} · escala relativa a la selección')
    for r in ultimos.itertuples(index=False):
        val = getattr(r,col_pm)
        nombre = html.escape(str(r.node))
        tooltip = f'{nombre}: {val:.2f}'
        popup = folium.Popup(f'<b>{nombre}</b><br>Fecha: {r.Time:%d/%m/%Y %H:%M}<br>{variable}: {val:.2f}<br>PM2.5: {r.pm2_5:.2f}<br>PM10: {r.pm10:.2f}<br>Antigüedad: {r.horas_antiguedad:.1f} h', max_width=310)
        folium.CircleMarker([r.latitude,r.longitude],radius=9,color='#25364a',weight=1,fill=True,fill_color=escala(val),fill_opacity=.9,tooltip=tooltip,popup=popup).add_to(mapa)
    escala.add_to(mapa)
    if len(ultimos)>1:
        mapa.fit_bounds([[ultimos.latitude.min(),ultimos.longitude.min()],[ultimos.latitude.max(),ultimos.longitude.max()]],padding=(24,24))
    st_folium(mapa, width=None, height=510, returned_objects=[])
    st.caption('La escala de color es relativa al mínimo y máximo visibles; no representa categorías oficiales de riesgo. Cada marcador corresponde a una medición real, sin interpolación espacial.')
    with st.expander('Ver lecturas representadas en el mapa'):
        st.dataframe(ultimos[['node','Time','pm2_5','pm10','horas_antiguedad']].sort_values(col_pm,ascending=False),use_container_width=True,hide_index=True)

st.subheader('02 · ¿Cómo evolucionó la concentración?')
st.write('La línea resume todas las mediciones disponibles de los nodos seleccionados hasta la fecha de referencia.')
freq = {'Diaria':'D','Semanal':'W','Mensual':'MS'}[periodo]
# Primero promedio por nodo y periodo, luego promedio entre nodos para evitar sobreponderar nodos con más lecturas.
temporal = historico[['Time','node',col_pm]].dropna().copy()
temporal['periodo'] = temporal.Time.dt.to_period(freq).dt.start_time
por_nodo = temporal.groupby(['periodo','node'],as_index=False)[col_pm].mean()
serie = por_nodo.groupby('periodo',as_index=False).agg(promedio=(col_pm,'mean'),nodos=('node','nunique'))
fig = px.line(serie,x='periodo',y='promedio',hover_data=['nodos'],labels={'periodo':'Fecha','promedio':f'{variable} · media de nodos','nodos':'Nodos con datos'})
fig.update_traces(line_color='#188b91')
fig.update_layout(margin=dict(l=10,r=10,t=20,b=10),height=350)
st.plotly_chart(fig,use_container_width=True)
st.caption('Primero se promedian las lecturas de cada nodo por periodo; después se calcula la media entre nodos. La cobertura de sensores cambia con el tiempo.')

st.subheader('03 · ¿Cómo se relacionan las partículas con el clima?')
meteorologicas = {'Temperatura':'temperature','Humedad':'humidity','Presión':'pressure'}
meteo = st.selectbox('Variable meteorológica',list(meteorologicas))
meteo_col = meteorologicas[meteo]
scatter = historico[[meteo_col,col_pm,'node']].replace([np.inf,-np.inf],np.nan).dropna()
if meteo_col=='pressure':
    scatter = scatter[scatter.pressure.between(850,1100)]
    st.caption('Para este gráfico se aplica un rango exploratorio de presión de 850 a 1100; no constituye una validación del instrumento.')
if len(scatter)>12000:
    scatter = scatter.sample(n=12000,random_state=42)
if not scatter.empty:
    fig_scatter=px.scatter(scatter,x=meteo_col,y=col_pm,opacity=.28,labels={meteo_col:meteo,col_pm:variable},render_mode='webgl')
    fig_scatter.update_traces(marker={'size':4,'color':'#188b91'})
    fig_scatter.update_layout(height=380,margin=dict(l=10,r=10,t=15,b=10))
    st.plotly_chart(fig_scatter,use_container_width=True)
    st.caption('Muestra reproducible de hasta 12,000 registros para mantener fluidez. Una asociación visual no demuestra causalidad.')
else:
    st.info('No hay observaciones válidas para este gráfico.')

with st.expander('Metodología y limitaciones'):
    st.markdown('''
- **Fuente:** archivo tidy proporcionado. No hay conexión a datos en vivo.
- **Mapa:** última observación de cada nodo con fecha menor o igual al corte, condicionada por el filtro de antigüedad.
- **Comparabilidad:** los sensores tienen periodos de operación distintos; una lectura antigua no representa el estado actual.
- **Escala:** los colores representan diferencias relativas, no límites regulatorios.
- **Presión:** existen registros faltantes y valores potencialmente erróneos; debe validarse antes de sacar conclusiones.
- **Cobertura:** Bahía de Kino se excluye por defecto para enfocar el mapa en la ciudad.
- **Unidad:** confirmar en la ficha técnica de los sensores si las concentraciones están expresadas en µg/m³.
''')
