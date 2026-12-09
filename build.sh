#!/usr/bin/env bash
# Render дээр ажиллах build скрипт. Алдаа гарвал тэр дор нь зогсоно.
set -o errexit

echo "--> Frontend build (React/Vite)"
cd frontend
npm ci
npm run build
cd ..

echo "--> Python хамаарлууд"
cd backend
pip install -r requirements.txt

echo "--> Static файлууд цуглуулах"
python manage.py collectstatic --no-input

echo "--> Баазын migration"
python manage.py migrate --no-input

echo "--> Build дууслаа"
