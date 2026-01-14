#!/bin/bash

rm -f db.sqlite3
python manage.py migrate
