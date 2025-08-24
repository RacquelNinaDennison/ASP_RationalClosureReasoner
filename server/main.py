from fastapi import FastAPI
from RationalClosureController import rational_closure_controller
from fastapi.middleware.cors import CORSMiddleware
app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"], 
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(rational_closure_controller.router, prefix="/rational-closure")
