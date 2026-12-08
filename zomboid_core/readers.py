from abc import ABC, abstractmethod
import csv
from pathlib import Path
from typing import Iterator, List, Union
from .models import Item


class DataReader(ABC):
    @abstractmethod
    def read_stream(self, source: Union[str, Path]) -> Iterator[Item]:
        pass

    def read_all(self, source: Union[str, Path]) -> List[Item]:
        return list(self.read_stream(source))


class CSVDataReader(DataReader):
    def __init__(self, delimiter: str = ","):
        self.delimiter = delimiter

    def read_stream(self, source: Union[str, Path]) -> Iterator[Item]:
        path = Path(source)
        with path.open(mode="r", encoding="utf-8", newline="") as file:
            reader = csv.DictReader(file, delimiter=self.delimiter)
            for row in reader:
                if not row or not row.get("ID"):
                    continue
                yield Item(
                    id=int(row["ID"].strip()),
                    name=row["Name"].strip(),
                    item_type=row["Type"].strip(),
                    condition=row["Condition"].strip(),
                    amount=int(row["Amount"].strip()),
                )


class JSONDataReader(DataReader):
    def read_stream(self, source: Union[str, Path]) -> Iterator[Item]:
        raise NotImplementedError("JSON reader is planned for future releases.")


class XMLDataReader(DataReader):
    def read_stream(self, source: Union[str, Path]) -> Iterator[Item]:
        raise NotImplementedError("XML reader is planned for future releases.")


class ReaderFactory:
    _readers = {
        ".csv": CSVDataReader,
        ".json": JSONDataReader,
        ".xml": XMLDataReader,
    }

    @classmethod
    def get_reader(cls, source: Union[str, Path]) -> DataReader:
        ext = Path(source).suffix.lower()
        reader_cls = cls._readers.get(ext)
        if not reader_cls:
            raise ValueError(f"Unsupported file format: {ext}")
        return reader_cls()
