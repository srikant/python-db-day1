docker run -d --name redis-demo -p 6379:6379 redis:7-alpine

python -m venv venv
venv\Scripts\activate
pip install fastapi uvicorn[standard] redis
uvicorn --version
uvicorn main:app --reload

curl -X POST http://localhost:8000/notify -H "Content-Type: application/json" -d '{"message":"Live coding is fun!"}'

curl.exe -X POST http://localhost:8000/notify -H "Content-Type: application/json" -d '{"message":"Live coding is fun!"}'