isort $(find pyexcel_text -name "*.py"|xargs echo) $(find tests -name "*.py"|xargs echo)
black -l 79 pyexcel_text
black -l 79 tests
