#IMPORTOK

from fastapi import APIRouter, HTTPException 
from pydantic import BaseModel

#ROUTER definialasa

router = APIRouter(
    prefix="/test",
    tags=["Practicing"]
)

#ADATMODELL 

class Machine(BaseModel):
    nev: str
    homerseklet: float
    aktiv: bool = True



#ADATBAZIS

machines: dict[int, Machine] = {}

#VEGPONTOK

@router.get("/ping")
def ping():

    return{"status":"ok"}

@router.post("/machines/{machine_id}")
def machine_creation(machine_id:int, machine: Machine):
    if machine_id in machines:
        raise HTTPException(status_code=400, detail="This ID is already taken.")

    machines[machine_id] = machine

    return{"letrehozva": machine_id}

@router.get("/machines/{machine_id}")
def machine_query(machine_id: int):
    if machine_id not in machines:
        raise HTTPException(status_code=404, detail="There is no such machine.")

    return machines[machine_id]

@router.get("/machines")
def all_machine():
    return machines


@router.put("/machines/{machine_id}")
def machine_update(machine_id: int, machine: Machine):
    if machine_id not in machines:
        raise HTTPException(status_code=404, detail="There is no such machine.")

    machines[machine_id] = machine

    return {"updated": machine_id}


@router.delete("/machines/{machine_id}")
def machine_delete(machine_id: int):
    if machine_id not in machines:
        raise HTTPException(status_code=404, detail="There is no such machine.")

    del machines[machine_id]

    return {"deleted": machine_id}

    
