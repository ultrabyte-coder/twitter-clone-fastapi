from setuptools import setup, find_packages

setup(
    name="twitter_clone_fastapi",
    version="0.1",
    packages=find_packages(),
    install_requires=[
        "fastapi>=0.68.0",
        "uvicorn>=0.15.0",
        "sqlalchemy>=1.4.0",
        "alembic>=1.7.3",
        "psycopg2-binary>=2.9.1",
        "python-dotenv>=0.19.0",
    ],
)
