from setuptools import setup, find_packages

setup(
    name="lightroom-guide",
    version="1.0.0",
    description="Generate Lightroom .xmp presets and editing guides from a photo and style description",
    packages=find_packages(),
    python_requires=">=3.10",
    install_requires=["anthropic>=0.25.0"],
    extras_require={"dev": ["pytest>=7.0"]},
    entry_points={
        "console_scripts": [
            "lightroom-guide=lightroom_guide.cli:main",
        ]
    },
)
