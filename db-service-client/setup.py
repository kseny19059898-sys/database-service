from setuptools import setup, find_packages
setup(
    name="db-service-client",
    version="1.0.0",
    packages=find_packages(),
    install_requires=[
        "faststream[rabbit]>=0.5.0",
        "pydantic>=2.5.0",
    ],
    python_requires=">=3.11",
)
