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


## Descarga los datos crudos (API de datos.sonora.gob.mx) y genera data/raw/FUENTES.md
.PHONY: download
download:
	$(PYTHON_INTERPRETER) -m src.dataset descargar


## Genera los conjuntos tidy en data/processed/ y los reportes de calidad en reports/
.PHONY: process
process:
	$(PYTHON_INTERPRETER) -m src.procesamiento calidad-aire


## Descarga y procesa todo
.PHONY: data
data: download process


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
