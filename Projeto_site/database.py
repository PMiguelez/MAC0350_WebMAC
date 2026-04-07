from typing import List, Optional
from sqlmodel import Field, Relationship, SQLModel, create_engine, Session

class Solve(SQLModel, table=True):
    person_id: Optional[int] = Field(
        default=None,
        foreign_key="person.id",
        primary_key=True,
    )
    problem_id: Optional[int] = Field(
        default=None,
        foreign_key="problem.id",
        primary_key=True,
    )


class Person(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str

    problems: List["Problem"] = Relationship(
        back_populates="people",
        link_model=Solve,
    )


class Problem(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str

    people: List["Person"] = Relationship(
        back_populates="problems",
        link_model=Solve,
    )

sqlite_file = "database.db"
sqlite_url = f"sqlite:///{sqlite_file}"

engine = create_engine(sqlite_url)

def create_db_and_tables():
    SQLModel.metadata.create_all(engine)
