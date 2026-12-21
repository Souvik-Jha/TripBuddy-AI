from fastapi import APIRouter, File, HTTPException, UploadFile, Depends, Form


router = APIRouter(
    prefix="/documents",
    tags=["Documents"],
)