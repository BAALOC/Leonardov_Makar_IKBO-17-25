# Конфигурационное управление

Леонардов Макар, ИКБО-17-25. Практические работы по варианту 12.

| Работа | Что реализовано | Документация |
| --- | --- | --- |
| ПР1 | Эмулятор оболочки с окном на Tkinter и виртуальной файловой системой из CSV. Этапы 1–3. | [PR1/README.md](PR1/README.md) |
| ПР2 | Граф зависимостей пакетов Alpine Linux с поиском циклов и фильтрацией. Этапы 1–3. | [PR2/README.md](PR2/README.md) |
| ПР3 | CSV-ассемблер и интерпретатор учебной виртуальной машины с XML-дампом памяти. Этапы 1–5. | [PR3/README.md](PR3/README.md) |

## Быстрый запуск

Команды выполняются из корня репозитория. ПР1 и ПР2 запускаются через
`uv` с Python 3.12. Для ПР1 нужна сборка Python с Tkinter. Для ПР3
достаточно Python 3.9 или новее. [Установка uv](https://docs.astral.sh/uv/getting-started/installation/).

**ПР1**. Запустить эмулятор с примером файловой системы.

```sh
./PR1/run.sh --vfs PR1/examples/vfs/deep.csv
```

**ПР2**. Построить граф пакета `A` по локальному тестовому репозиторию.

```sh
./PR2/run.sh --test-mode --package A --repo PR2/examples/repos/diamond.txt
```

**ПР3**. Собрать программу умножения вектора на 224 и выгрузить результат
из памяти по адресам 256–264.

```sh
mkdir -p PR3/build
./PR3/run.sh assemble PR3/examples/vector_sequential.csv PR3/build/vector.bin
./PR3/run.sh interpret PR3/build/vector.bin PR3/build/vector.xml 256 264
cat PR3/build/vector.xml
```

Команды запуска тестов и дополнительные примеры приведены в README каждой
работы.
