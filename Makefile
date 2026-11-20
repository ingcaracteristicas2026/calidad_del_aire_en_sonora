#################################################################################
# GLOBALS                                                                       #
#################################################################################

PROJECT_NAME = calidad_del_aire_en_sonora
PYTHON_VERSION = 3.12
PYTHON_INTERPRETER = python

#################################################################################
# COMMANDS                                                                      #
#################################################################################


## Install Python dependencies
.PHONY: requirements
requirements:
	$(PYTHON_INTERPRETER) -m pip install -U pip
	$(PYTHON_INTERPRETER) -m pip install -r requirements.txt
	



## Delete all compiled Python files
.PHONY: clean
clean:
	find . -type f -name "*.py[co]" -delete
	find . -type d -name "__pycache__" -delete


## Lint using flake8, black, and isort (use `make format` to do formatting)
.PHONY: lint
lint:
	flake8 src
	isort --check --diff src
	black --check src

## Format source code with black
.PHONY: format
format:
	isort src
	black src





## Set up Python interpreter environment
.PHONY: create_environment
create_environment:
	@bash -c 'if [ -n "$$(command -v virtualenvwrapper.sh 2>/dev/null)" ]; then \
		source "$$(command -v virtualenvwrapper.sh)"; \
		mkvirtualenv $(PROJECT_NAME) --python=$(PYTHON_INTERPRETER); \
	elif uname -s | grep -qiE "MINGW|MSYS|CYGWIN|Windows"; then \
		mkvirtualenv.bat $(PROJECT_NAME) --python=$(PYTHON_INTERPRETER); \
	else \
		python -m venv .venv; \
		echo ">>> New venv created in .venv. Activate with:"; \
		echo "source .venv/bin/activate"; \
	fi'
	@echo ">>> If using virtualenvwrapper, activate with: workon $(PROJECT_NAME)"
	



#################################################################################
# PROJECT RULES                                                                 #
#################################################################################


## Genera los tidy del INEGI (DENUE), REMAH/RUOA y GEE con sus diccionarios; se salta lo que ya existe (FORZAR=1 regenera)
.PHONY: data
data:
	$(PYTHON_INTERPRETER) -m src.pipeline $(if $(FORZAR),--forzar,)


## Fase 1 (fuente descartada): descarga las mediciones de la PROAES (API de datos.sonora.gob.mx)
.PHONY: download
download:
	$(PYTHON_INTERPRETER) -m src.dataset descargar


## Fase 1 (fuente descartada): genera los tidy de la PROAES y sus reportes de calidad
.PHONY: process
process:
	$(PYTHON_INTERPRETER) -m src.procesamiento calidad-aire


## Fase 1 (fuente descartada): descarga y procesa la PROAES
.PHONY: data_proaes
data_proaes: download process


## Descarga lo que falte de Google Earth Engine (requiere GEE_PROJECT en .env y earthengine authenticate) y rearma sus tidy
.PHONY: data_gee
data_gee:
	GEE_ACTUALIZAR=1 $(PYTHON_INTERPRETER) -m src.pipeline --solo gee --forzar


## Regenera los diccionarios de datos (references/diccionarios/) a partir de los tidy existentes
.PHONY: diccionarios
diccionarios:
	$(PYTHON_INTERPRETER) -m src.diccionarios


## Genera las figuras del reporte y la presentación en reports/figures/ (requiere los tidy de REMAH)
.PHONY: figures
figures:
	$(PYTHON_INTERPRETER) -m src.plots


#################################################################################
# Self Documenting Commands                                                     #
#################################################################################

.DEFAULT_GOAL := help

define PRINT_HELP_PYSCRIPT
import re, sys; \
lines = '\n'.join([line for line in sys.stdin]); \
matches = re.findall(r'\n## (.*)\n[\s\S]+?\n([a-zA-Z_-]+):', lines); \
print('Available rules:\n'); \
print('\n'.join(['{:25}{}'.format(*reversed(match)) for match in matches]))
endef
export PRINT_HELP_PYSCRIPT

help:
	@$(PYTHON_INTERPRETER) -c "${PRINT_HELP_PYSCRIPT}" < $(MAKEFILE_LIST)
