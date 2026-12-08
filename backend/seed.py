"""Regenerate sample data:  python seed.py"""
from container import repos
from services.seed_service import seed
if __name__ == "__main__":
    print(seed(repos))
