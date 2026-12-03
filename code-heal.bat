@echo off
pushd "%~dp0ai-code-healer"
python -m code_heal.cli %*
popd
