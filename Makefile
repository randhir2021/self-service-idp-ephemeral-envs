PYTHON ?= python
.PHONY: bootstrap lint security test check up-local down-local eval
bootstrap:
	$(PYTHON) -m scripts.bootstrap
	$(PYTHON) -m scripts.check prepare
lint security test:
	$(PYTHON) -m scripts.check $@
check: lint security test
up-local down-local:
	@echo "Local control-plane lifecycle requires IDP-02; no resources changed." >&2
	@exit 2
eval:
	@echo "Lifecycle benchmark requires IDP-06; no measurement performed." >&2
	@exit 2
