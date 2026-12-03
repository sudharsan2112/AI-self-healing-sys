from setuptools import setup, find_packages

setup(
    name="ai-code-healer",
    version="1.0.0",
    packages=find_packages(),
    install_requires=[
        "click>=8.0.0",
        "rich>=13.0.0",
    ],
    entry_points={
        "console_scripts": [
            "code-heal=code_heal.cli:main",
            "ai-fix=code_heal.cli:main",
        ],
    },
    author="AI Reliability Engineer",
    description="Autonomous Code Repair & Self-Healing CLI",
)
