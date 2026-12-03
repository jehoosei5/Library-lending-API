from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select
from database import get_session
from schema import MemberCreate, MemberRead, Member, MemberUpdate
from typing import Optional

#create a router for member-related endpoints
app = APIRouter(
    prefix="/members",
    tags=["Members"]
)

#create a member
@app.post("/", response_model=MemberRead)
def create_member(member: MemberCreate, session: Session = Depends(get_session)):
    db_member = Member.model_validate(member)
    session.add(db_member)
    session.commit()
    session.refresh(db_member)
    return db_member

#list all members with pagination
@app.get("/", response_model=list[MemberRead])
def list_members(skip: int, limit: int, session: Session = Depends(get_session)):
    query = select(Member).offset(skip).limit(limit)
    members = session.exec(query).all()
    return members

#get member
@app.get("/get_member", response_model=list[MemberRead])
def get_member(
    member_id: Optional[int] = Query(None, description="The ID of the member to retrieve"),
    email: Optional[str] = Query(None, description="The email of the member to retrieve"),
    name: Optional[str] = Query(None, description="The name of the member to retrieve"),
    session: Session = Depends(get_session)
):
    
    query = select(Member)
    
    if member_id is not None:
        query = query.where(Member.id == member_id)
        
    if email is not None:
        query = query.where(Member.email == email)
        
    if name is not None:
        query = query.where(Member.name.ilike(f"%{name}%"))
        
    members = session.exec(query).all()
    if not members:
        raise HTTPException(status_code=404, detail="Member not found")
    return members

#update a member
@app.patch("/{member_id}", response_model=MemberRead)
def update_member(member_id: int, member: MemberUpdate, session: Session = Depends(get_session)):
    db_member = session.get(Member, member_id)
    if not db_member:
        raise HTTPException(status_code=404, detail="Member not found")
    member_data = member.model_dump(exclude_unset=True)
    for key, value in member_data.items():
        setattr(db_member, key, value)
    session.add(db_member)
    session.commit()
    session.refresh(db_member)
    return db_member

#delete a member
@app.delete("/{member_id}")
def delete_member(member_id: int, session: Session = Depends(get_session)):
    db_member = session.get(Member, member_id)
    if not db_member:
        raise HTTPException(status_code=404, detail="Member not found")
    session.delete(db_member)
    session.commit()
    return {"message": "Member deleted successfully"}