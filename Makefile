# SDR lab: environment and task runner.
#
# The venv is built on the *system* Python with system site-packages so that
# the distro-provided UHD / SoapySDR / GNU Radio bindings (not on PyPI) are
# importable alongside the uv-managed dependencies.

SYSTEM_PYTHON ?= /usr/bin/python3
VENV          := .venv
UV            ?= uv
L             ?= 00

.DEFAULT_GOAL := help

.PHONY: help
help: ## Show this help
	@awk 'BEGIN {FS = ":.*##"} /^[a-zA-Z0-9_-]+:.*##/ {printf "  \033[36m%-16s\033[0m %s\n", $$1, $$2}' $(MAKEFILE_LIST)

.PHONY: init
init: ## Create venv (system Python + system site-packages) and install deps
	@command -v $(UV) >/dev/null || { echo "uv not found: https://docs.astral.sh/uv/"; exit 1; }
	$(UV) venv --allow-existing --system-site-packages --python $(SYSTEM_PYTHON) $(VENV)
	$(UV) sync
	@$(MAKE) --no-print-directory check-bindings

.PHONY: init-isolated
init-isolated: ## Create an isolated venv (no hardware bindings; DSP labs only)
	$(UV) venv --allow-existing $(VENV)
	$(UV) sync

.PHONY: init-all
init-all: init ## init + IIO extra (pyadi-iio) + Jupyter
	$(UV) sync --extra iio --group notebook

.PHONY: sync
sync: ## Re-sync dependencies from uv.lock
	$(UV) sync

.PHONY: lock
lock: ## Update uv.lock after editing pyproject.toml
	$(UV) lock

.PHONY: test
test: ## Run the test suite
	$(UV) run pytest -q

.PHONY: lint
lint: ## Lint with ruff
	$(UV) run ruff check src tests labs

.PHONY: fmt
fmt: ## Format with ruff
	$(UV) run ruff format src tests labs
	$(UV) run ruff check --fix src tests labs

.PHONY: lab
lab: ## Run a lab, e.g. `make lab L=03` (figures go to labs/<lab>/out/)
	@dir=$$(ls -d labs/$(L)-*/ 2>/dev/null | head -1); \
	if [ -z "$$dir" ]; then echo "no lab matching labs/$(L)-*"; exit 1; fi; \
	echo ">> $$dir"; $(UV) run python $${dir}lab.py $(ARGS)

.PHONY: labs
labs: ## Run every lab that works without hardware
	@for d in labs/[0-9][0-9]-*/; do \
		[ -f "$${d}lab.py" ] || continue; \
		echo ">> $$d"; $(UV) run python "$${d}lab.py" || exit 1; \
	done

.PHONY: notebook
notebook: ## Launch JupyterLab (labs are # %% cell scripts; open with jupytext or VS Code)
	$(UV) run --group notebook jupyter lab

.PHONY: check-bindings
check-bindings: ## Report which hardware Python bindings are importable
	@$(UV) run python -m sdrlab bindings

.PHONY: probe
probe: ## Look for attached radios (UHD, SoapySDR, IIO)
	@$(UV) run python -m sdrlab probe

.PHONY: sys-deps
sys-deps: ## Print the Arch packages needed for hardware work (does not install)
	@echo "Official repos:"
	@echo "  sudo pacman -S --needed libuhd soapysdr soapyuhd libiio gnuradio gnuradio-companion gqrx wireshark-qt"
	@echo "  sudo uhd_images_downloader    # USRP FPGA/firmware images"
	@echo "AUR (yay -S ...):"
	@echo "  sdrpp-git inspectrum urh dump1090-fa gr-gsm-git srsran open5gs"
	@echo "Then re-run: make init"

.PHONY: clean
clean: ## Remove lab outputs and caches (keeps captures and venv)
	rm -rf labs/*/out .pytest_cache .ruff_cache
	find . -name __pycache__ -type d -prune -exec rm -rf {} +

.PHONY: distclean
distclean: clean ## Also remove the venv
	rm -rf $(VENV)
