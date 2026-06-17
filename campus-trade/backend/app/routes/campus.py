from flask import Blueprint
from app.models.campus import Campus
from app.utils.response import success

campus_bp = Blueprint("campus", __name__)


@campus_bp.route("", methods=["GET"])
def list_campuses():
    campuses = Campus.query.all()
    return success([c.to_dict() for c in campuses])
