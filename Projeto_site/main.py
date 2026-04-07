from fastapi import FastAPI, Request, HTTPException, Form
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlmodel import Field, Relationship, SQLModel, create_engine, Session, select
from pydantic import BaseModel

from model import Solve, Person, Problem

sqlite_file = "database.db"
sqlite_url = f"sqlite:///{sqlite_file}"

engine = create_engine(sqlite_url)

def create_db_and_tables():
    SQLModel.metadata.create_all(engine)

app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

@app.on_event("startup")
def on_startup():
    create_db_and_tables()

@app.post("/resolvidos")
def addSolve(person_id: int, problem_id: int):
    with Session(engine) as session:
        solve = Solve(
            person_id=person_id,
            problem_id=problem_id
        )

        person = session.get(Person, person_id)
        problem = session.get(Problem, problem_id)
        if not person or not problem:
            raise HTTPException(404, "Pessoa ou problema nao encontrado")

        session.add(solve)
        session.commit()

        return solve

@app.post("/pessoas")
def addPerson(name : str = Form(...)):
    with Session(engine) as session:
        person = Person(name=name)
        session.add(person)
        session.commit()
        session.refresh(person)
        return person

def getPeople(search = ""):
    with Session(engine) as session:
        query = select(Person).where(Person.name.contains(search))
        return session.exec(query).all()

@app.get("/pessoas", response_class = HTMLResponse)
def listPeople(request : Request, search : str = ""):
    people = getPeople(search)
    return templates.TemplateResponse(request, "people.html", {"people" : people})

@app.delete("/pessoas", response_class=HTMLResponse)
def removePerson(person_id : int):
    with Session(engine) as session:
        person = session.exec(select(Person).where(Person.id == person_id)).first()

        if not person:
            raise HTTPException(404, "Pessoa nao encontrada")

        session.delete(person)
        session.commit()

        return HTMLResponse(content=f"<p>{person.name} foi deletado(a)!</p>")

@app.put("/pessoas", response_class=HTMLResponse)
def updatePerson(person_id : int, name : str = Form(...)):
    with Session(engine) as session:
        person = session.exec(select(Person).where(Person.id == person_id)).first()

        if not person:
            raise HTTPException(404, "Pessoa nao encontrada")

        person.name = name
        session.commit()
        session.refresh(person)

        return HTMLResponse(content=f"<p>{person.name} foi atualizado(a)!</p>")
    

@app.post("/problemas")
def addProblem(title : str = Form(...)):
    with Session(engine) as session:
        problem = Problem(title=title)
        session.add(problem)
        session.commit()
        session.refresh(problem)
        return problem

def getProblems(search = ""):
    with Session(engine) as session:
        query = select(Problem).where(Problem.title.contains(search))
        return session.exec(query).all()

@app.get("/problemas", response_class = HTMLResponse)
def listProblems(request : Request, search : str = ""):
    problems = getProblems(search)
    return templates.TemplateResponse(request, "problems.html", {"problems" : problems})

@app.delete("/problemas", response_class=HTMLResponse)
def removeProblem(problem_id : int):
    with Session(engine) as session:
        problem = session.exec(select(Problem).where(Problem.id == problem_id)).first()

        if not problem:
            raise HTTPException(404, "Pessoa nao encontrada")

        session.delete(problem)
        session.commit()

        return HTMLResponse(content=f"<p>{problem.title} foi deletado(a)!</p>")

@app.put("/problemas", response_class=HTMLResponse)
def updatePerson(problem_id : int, title : str = Form(...)):
    with Session(engine) as session:
        problem = session.exec(select(Problem).where(Problem.id == problem_id)).first()

        if not problem:
            raise HTTPException(404, "Pessoa nao encontrada")

        problem.title = title
        session.commit()
        session.refresh(problem)

        return HTMLResponse(content=f"<p>{problem.title} foi atualizado(a)!</p>")

@app.get("/solves")
def solves(request: Request, person_id : int):
    with Session(engine) as session:
        person = session.exec(select(Person).where(Person.id == person_id)).first()

        if not person:
            raise HTTPException(404, "Pessoa nao encontrada")

        return templates.TemplateResponse(request, "solves.html", {"person": person})

@app.get("/adicionar_solves", response_class = HTMLResponse)
def listNewProblems(request : Request, person_id : int, search : str = ""):
    with Session(engine) as session:
        person = session.exec(select(Person).where(Person.id == person_id)).first()

        if not person:
            raise HTTPException(404, "Pessoa nao encontrada")
            
        problems = getProblems(search)
        problems = [x for x in problems if x not in person.problems]
    
    return templates.TemplateResponse(request, "problems_add_solve.html", {"problems" : problems, "person": person})

@app.post("/solves", response_class = HTMLResponse)
def addProblem(problem_id : int, person_id : int):
    with Session(engine) as session:
        person = session.exec(select(Person).where(Person.id == person_id)).first()
        problem = session.exec(select(Problem).where(Problem.id == problem_id)).first()

        if not person:
            raise HTTPException(404, "Pessoa nao encontrada")
        if not problem:
            raise HTTPException(404, "Problema nao encontrado")

        person.problems.append(problem)
        problem.people.append(person)
        
        session.commit()
        session.refresh(person)
        session.refresh(problem)
        
        return HTMLResponse(content=f"<p> {problem.title} </p>")

@app.get("/", response_class = HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse(request, "home.html")

@app.get("/criar", response_class = HTMLResponse)
def create(request: Request):
    return templates.TemplateResponse(request, "criar.html")
