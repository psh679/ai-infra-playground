from fastapi import FastAPI, HTTPException, status, Query, Response, Depends
from pydantic import BaseModel,validator
from typing import List, Optional

from app.db import (
    create_contact,
    get_contacts,
    get_contact_by_id,
    delete_contact,
    init_db,
    update_contact,
    get_db,
)

app = FastAPI(title="AI Infra Playground - Simple Serving")


class Contact(BaseModel):
    id: int
    name: str
    phone: str
    email: str
    address: str = ""
    note: str = ""


class ContactCreate(BaseModel):
    name: str
    phone: str
    email: str
    address: str = ""
    note: str = ""

    @validator("name", "phone", "email")
    def not_blank(cls, value):
        value = value.strip()
        if not value:
            raise ValueError("字段不能为空")
        return value

@app.on_event("startup")
def startup_event():
    init_db()


@app.get("/")
def root():
    return {"message": "Hello AI infra — from FastAPI"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/contacts", response_model=List[Contact])
def list_contacts(
    db=Depends(get_db),
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    q: Optional[str] = Query(
        None,
        description="Filter by name or email (substring match)",
    ),
    name: Optional[str] = Query(
        None,
        description="Filter by name (substring match)",
    ),
):
    return get_contacts(
        db=db,
        limit=limit,
        offset=offset,
        q=q,
        name=name,
    )

@app.get("/contacts/{contact_id}", response_model=Contact)
def get_contact(
    contact_id: int,
    db=Depends(get_db),
):
    contact = get_contact_by_id(db, contact_id)
    if contact is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="contact not found")
    return contact


@app.post("/contacts", response_model=Contact, status_code=status.HTTP_201_CREATED)
def create_contact_endpoint(contact: ContactCreate, db=Depends(get_db)):
    try:
        return create_contact(db, contact.dict())
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc


@app.delete("/contacts/{contact_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_contact_endpoint(contact_id: int, db=Depends(get_db)):
    ok = delete_contact(db, contact_id)
    if not ok:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="contact not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@app.put("/contacts/{contact_id}", response_model=Contact)
def update_contact_endpoint(contact_id: int, contact: ContactCreate, db=Depends(get_db)):
    try:
        updated_contact = update_contact(db, contact_id, contact.dict())
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc

    if updated_contact is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="contact not found",
        )

    return updated_contact


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
