# Commands (run from repo root, venv active)
python -m pip install -r analysis/requirements.txt
python -m pip install -e .
python -m pylint pptx2md --reports=y
python -m flake8 pptx2md --count --statistics
python -m mypy pptx2md
python -m mypy --strict pptx2md
python -m bandit -r pptx2md
python -m radon cc -s -a pptx2md
python -m radon mi -s pptx2md
python -m radon raw -s pptx2md
python -m pylint --disable=all --enable=duplicate-code pptx2md
