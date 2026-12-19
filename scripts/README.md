# Скрипты Public APIs

В этом каталоге содержатся все скрипты проверки и тестирования, используемые в Public APIs.

```bash
scripts
│   github_pull_request.sh  # used to validate changes of a pull request
│   requirements.txt  # contains dependencies of validate package
│
├───tests  # contains all unit tests from the validate package
│       test_validate_format.py
│       test_validate_links.py
│
└───validate  # validate package
        format.py
        links.py
```

## Установка зависимостей

Для использования этих скриптов необходимо установить [python](https://www.python.org/).

Также необходимо установить зависимости пакета проверки; для этого используйте [менеджер пакетов pip](https://pypi.org/project/pip/):

```bash
$ python -m pip install -r scripts/requirements.txt
```

## Запуск проверок

Чтобы запустить проверку формата файла `README.md`, находясь в корневом каталоге public-apis, выполните:

```bash
$ python scripts/validate/format.py README.md
```

Чтобы запустить проверку ссылок файла `README.md`, находясь в корневом каталоге public-apis, выполните:

```bash
$ python scripts/validate/links.py README.md
```

Поскольку ссылок для проверки много, этот процесс может занять некоторое время. Если ваша цель — не проверить работоспособность ссылок, а только проверить их на дубликаты, выполните:

```bash
$ python scripts/validate/links.py README.md -odlc
```

*`-odlc` — сокращение от `--only_duplicate_links_checker`*

## Запуск тестов

Чтобы запустить все тесты, необходимо перейти в каталог scripts:

```bash
$ cd scripts
```

затем выполните:

```bash
$ python -m unittest discover tests/ --verbose
```

Чтобы запустить только тесты формата, выполните:

```bash
$ python -m unittest discover tests/ --verbose --pattern "test_validate_format.py"
```

Чтобы запустить только тесты ссылок, выполните:

```bash
$ python -m unittest discover tests/ --verbose --pattern "test_validate_links.py"
```
