PYTHON ?= python

.PHONY: test lint eval clean

test:
	$(PYTHON) -m unittest discover -s tests

eval:
	$(PYTHON) -m rag.eval

# poor man's lint: make sure everything at least compiles
lint:
	$(PYTHON) -m compileall -q ask.py rag tests

clean:
	rm -rf .index_cache.json .chunk_cache.json .answer_cache.json __pycache__ rag/__pycache__ tests/__pycache__
