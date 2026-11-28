from wsgiref.simple_server import make_server
from app import application


def run_server():

    server = make_server("127.0.0.1", 8000, application)

    print("Server running on port 8000...")


    server.serve_forever()

run_server()
