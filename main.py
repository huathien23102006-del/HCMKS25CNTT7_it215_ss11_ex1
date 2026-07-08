from fastapi import FastAPI
from fastapi import Depends
from fastapi import HTTPException
from fastapi import Request

from sqlalchemy.orm import Session

from datetime import datetime, timezone

from database import Base
from database import engine
from database import get_db

from models import ParkingSlot
from schemas import ParkingSlotCreate

Base.metadata.create_all(bind=engine)

app = FastAPI()

def response_data(
    statusCode,
    message,
    error,
    data,
    path
):
    return {
        "statusCode": statusCode,
        "message": message,
        "error": error,
        "data": data,
        "path": path,
        "timestamp": datetime.now(timezone.utc).isoformat()
    }

@app.post("/parking-slots")
def create_slot(
    parking: ParkingSlotCreate,
    request: Request,
    db: Session = Depends(get_db)
):

    try:

        slot = ParkingSlot(
            slot_code=parking.slot_code,
            zone_name=parking.zone_name,
            max_weight=parking.max_weight,
            is_available=parking.is_available
        )

        db.add(slot)

        db.commit()

        db.refresh(slot)

        return response_data(
            201,
            "Thêm vị trí đỗ xe thành công",
            None,
            {
                "id": slot.id,
                "slot_code": slot.slot_code,
                "zone_name": slot.zone_name,
                "max_weight": slot.max_weight,
                "is_available": slot.is_available
            },
            str(request.url.path)
        )

    except Exception as e:

        db.rollback()

        raise HTTPException(
            status_code=400,
            detail=str(e)
        )

@app.get("/parking-slots")
def get_all_slots(
    request: Request,
    db: Session = Depends(get_db)
):

    slots = db.query(ParkingSlot).all()

    result = []

    for slot in slots:

        result.append({
            "id": slot.id,
            "slot_code": slot.slot_code,
            "zone_name": slot.zone_name,
            "max_weight": slot.max_weight,
            "is_available": slot.is_available
        })

    return response_data(
        200,
        "Danh sách vị trí đỗ xe",
        None,
        result,
        str(request.url.path)
    )

@app.get("/parking-slots/{slot_id}")
def get_slot(
    slot_id: int,
    request: Request,
    db: Session = Depends(get_db)
):

    slot = db.query(ParkingSlot).filter(
        ParkingSlot.id == slot_id
    ).first()

    if slot is None:

        raise HTTPException(
            status_code=404,
            detail="Parking slot not found"
        )

    return response_data(
        200,
        "Lấy thông tin thành công",
        None,
        {
            "id": slot.id,
            "slot_code": slot.slot_code,
            "zone_name": slot.zone_name,
            "max_weight": slot.max_weight,
            "is_available": slot.is_available
        },
        str(request.url.path)
    )

