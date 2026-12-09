#!/usr/bin/env bash
# Render дээр ажиллах build скрипт. Алдаа гарвал тэр дор нь зогсоно.
set -o errexit

echo "--> Frontend build (React/Vite)"
cd frontend
# npm ci нь lockfile-аас яг таг суулгана. Хэрэв lockfile тухайн платформын
# хоёртын файлыг агуулаагүй бол (npm-ийн optional dependency алдаа,
# npm/cli#4828) npm install руу шилжиж аварна.
npm ci || { echo "    npm ci бүтсэнгүй — npm install-аар дахин оролдож байна"; rm -rf node_modules; npm install; }
npm run build
cd ..

echo "--> Python хамаарлууд"
cd backend
pip install -r requirements.txt

echo "--> Static файлууд цуглуулах"
python manage.py collectstatic --no-input

echo "--> Баазын migration"
python manage.py migrate --no-input

# Бааз хоосон байвал л дууг ачаална (админаар хийсэн засварыг дарж бичихгүй)
echo "--> Дууны сан"
python manage.py seed_songs

# Админ хэрэглэгч — Render дээр DJANGO_SUPERUSER_* хувьсагчууд тохируулсан үед л үүснэ
if [ -n "$DJANGO_SUPERUSER_USERNAME" ] && [ -n "$DJANGO_SUPERUSER_PASSWORD" ]; then
  echo "--> Админ хэрэглэгч"
  python manage.py createsuperuser --no-input --username "$DJANGO_SUPERUSER_USERNAME"     --email "${DJANGO_SUPERUSER_EMAIL:-admin@example.com}" || echo "    (аль хэдийн байна)"
fi

echo "--> Build дууслаа"
