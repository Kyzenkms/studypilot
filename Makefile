.PHONY: test check challenge bench verify gui replay docker

PYTHON ?= python

test:
	$(PYTHON) -m unittest discover -s tests -v

check:
	$(PYTHON) agent.py --check

challenge:
	$(PYTHON) agent.py --challenge

bench:
	$(PYTHON) agent.py --bench

verify:
	$(PYTHON) agent.py --verify output

gui:
	$(PYTHON) agent.py --gui --replay

docker:
	docker build -t studypilot . && docker run --rm -p 8765:8765 studypilot
