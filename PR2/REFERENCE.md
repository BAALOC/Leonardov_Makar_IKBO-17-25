# ПР2. Примеры и справочные материалы

[К основной документации](README.md)

## 14. Примеры использования

Реальный репозиторий Alpine (нужен интернет):

```sh
./run.sh --package curl --repo https://dl-cdn.alpinelinux.org/alpine/latest-stable/main/x86_64
./run.sh --package curl --repo https://dl-cdn.alpinelinux.org/alpine/latest-stable/main/x86_64 --filter musl
```

Тестовый репозиторий:

```sh
./run.sh --test-mode --package A --repo examples/repos/diamond.txt
```

```
Dependency graph of A:
A -> B, C
B -> D
D -> (none)
C -> D
Packages: 4
Cycles: 0
```

Циклы:

```sh
./run.sh --test-mode --package A --repo examples/repos/cycles.txt
```

```
Dependency graph of A:
A -> B, C
B -> A
C -> D
D -> C, E
E -> E
Packages: 5
Cycles: 3
  A -> B -> A
  C -> D -> C
  E -> E
```

Фильтр:

```sh
./run.sh --test-mode --package A --repo examples/repos/names.txt --filter BC
./run.sh --test-mode --package A --repo examples/repos/tree.txt --filter B
```

Второй вариант:

```
Dependency graph of A:
A -> C
C -> F
F -> (none)
Packages: 3
Cycles: 0
```

(`B` исключён вместе с `D` и `E`, доступными только через него.)

Ошибки:

```
$ ./run.sh --test-mode --package Z --repo examples/repos/tree.txt
depgraph: error: package 'Z' not found in repository

$ ./run.sh --test-mode --package A --repo examples/repos/broken/duplicate.txt
depgraph: error: examples/repos/broken/duplicate.txt:3: duplicate package 'A'
```

Сообщение при проблеме с сетью выглядит так (текст причины зависит от
системы):

```
depgraph: error: cannot download https://localhost:1/main/APKINDEX.tar.gz: [Errno 61] Connection refused
```

---

## 15. Скрипты ОС

Лежат в `scripts/`. Запускаются из любого места, сами переходят в папку
проекта: `sh scripts/test_graph.sh`. Каждый вызов печатает команду, её
вывод и код возврата.

| Скрипт | Что показывает |
|---|---|
| `scripts/test_params_errors.sh` | ошибки каждого параметра (код 2) |
| `scripts/test_graph.sh` | цепочка, дерево, ромб, циклы, лист, несвязные части |
| `scripts/test_filter.sh` | фильтр на разных репозиториях |
| `scripts/test_repo_errors.sh` | неверные файлы тестового репозитория, пакет не найден |
| `scripts/test_apk.sh` | реальный репозиторий Alpine и ошибки загрузки (нужна сеть) |

---

## 16. Что сознательно не сделано

По условию — «первые три этапа, ни больше ни меньше»:

- **Этап 4** (дополнительные операции) — не реализован;
- **Этап 5** (визуализация): рисование PNG и ASCII-дерева не делается.
  Параметры `--output` и `--ascii-tree` уже принимаются и проверяются, но
  пока ничего не меняют: результат всегда печатается списком связей;
- берётся только один индекс (указанный в `--repo`);
- версии пакетов не сравниваются — ограничения версий отбрасываются;
- сторонних пакетов и системных менеджеров (`apk`, `pip`) не используется.

---

## 17. Словарик

| Слово | Значение |
|---|---|
| Пакет | устанавливаемая программа или библиотека |
| Зависимость | пакет, без которого этот не работает |
| Транзитивная зависимость | зависимость зависимости |
| Граф | вершины (пакеты) + стрелки (зависимости) |
| Лист | пакет без зависимостей (или без описания в репозитории) |
| Корень | пакет, с которого начинается обход (то, что в `--package`) |
| DFS | обход «в глубину»: идти по цепочке до конца, потом возвращаться |
| Рекурсия | функция вызывает сама себя; `visit` вызывает `visit` для зависимости |
| Цикл | зависимости замыкаются в круг |
| Путь/тропинка (`path`) | стек пакетов от корня до текущего; по нему находят циклы |
| Провайдер | пакет, предоставляющий виртуальное имя (`so:…`, `cmd:…`) |
| Виртуальное имя | «возможность», которую даёт пакет, а не имя пакета |
| `APKINDEX` | индекс репозитория Alpine: список пакетов с их полями |
| `Protocol` | описание «что должен уметь объект» без наследования |
| stderr | поток для сообщений об ошибках |
| Код возврата | число, с которым программа завершается: 0 — всё хорошо |
| `dataclass` | способ коротко описать класс-«контейнер» с полями |
