import json
import re 
import random
import string

class Request:
    def __init__(self, method, path, path_params, content_type, content_length, wsgi_input , query_string):
        self.method = method
        self.path = path
        self.path_params = path_params
        self.content_type = content_type
        self.content_length = content_length
        self.wsgi_input = wsgi_input
        self.query_string = query_string

def application(environ, start_response):
    path = environ.get("PATH_INFO")
    method = environ.get("REQUEST_METHOD")
    request_content_type = environ.get("CONTENT_TYPE")
    query_string = environ.get("QUERY_STRING")

    handler = None
    path_params = ()
    path_exists = False

    for (route_method, route_path ),(pattern ,function) in app.routes.items():
        result = pattern.match(path)

        if result :
            path_exists = True

            if route_method == method :
                handler = function
                path_params = result.groups()
                break

    if not path_exists : 
        status = "404 NOT FOUND"
        response = b"incorrect route"
        response_content_type = "text/plain"

    else :
        if handler is None : 
            status = "405 METHOD NOT ALLOWED"
            response = b"METHOD NOT ALLOWED"
            response_content_type = "text/plain"

        else:
            req = Request(
                method=method,
                path=path,
                path_params=path_params,
                content_type=request_content_type,
                content_length=environ.get("CONTENT_LENGTH"),
                wsgi_input=environ.get("wsgi.input"),
                query_string=environ.get("QUERY_STRING")
            )
            
            is_blocked = False
            for mw in app.middlewares:
                result = mw(req)  
                if result is not None:
                    status, response = result
                    response_content_type = "text/plain"
                    is_blocked = True
                    break  

            if not is_blocked:
                status, response = handler(req)
                response_content_type = "text/plain"

    headers = [
            ("Content-Type", response_content_type),
            ("Content-Length", str(len(response)))
        ]

    start_response(status, headers)
    return [response]


global all_notes
all_notes = {
    1: {
        1: {
            "title": "Python Framework Banana Seekha", 
            "content": "Aaj maine apna khud ka mini web framework banaya. WSGI aur Routing samajh aa gayi."
        },
        2: {
            "title": "Dynamic Routing Ka Kamaal", 
            "content": "Regex ka use karke URL se parameters nikalna bahut interesting tha."
        },
        3: {
            "title": "Weekend Vibes", 
            "content": "Coding se break lekar thodi si chai aur samosa."
        }
    },
    
    2: {
        1: {
            "title": "Manali Trip 2026", 
            "content": "Pahadon mein maza aa gaya. Snowfall dekhi aur maggi khayi."
        },
        2: {
            "title": "Solo Backpacking Tips", 
            "content": "Hamesha light travel karo aur local logon se baat karo."
        }
    },
    3: {
        1: {
            "title": "Biryani Review", 
            "content": "Aaj ke dinner mein Hyderabadi Biryani thi. Swad mein ekdum lajawab!"
        }
    }
}

class App():
    def __init__(self):
        self.routes = {} 
        self.middlewares = []

    def use(self, middleware_func):
        self.middlewares.append(middleware_func)

    def route(self, url , methods = ["GET"] ): 
        pattern = re.compile("^" + re.sub(r"\{.*?\}", r"(\\d+)", url) + "$")    

        def decorator(function):
            for method in methods:
                self.routes[(method, url)] = (pattern, function)   
            return function  
        return decorator


app = App()

def logging_middleware(req):
    print(f"📥 INCOMING REQUEST : {req.method} {req.path}")
    return None

def auth_middleware(req):
    path = req.path
    query = req.query_string

    if query and "token=" in query:
        token = query.split("token=")[-1]
    else:
        token = None

    if path.startswith("/login") or path.startswith("/register") or path.startswith("/show_users"):
        return None
    
    if path.startswith("/add_fresh_note") or path.startswith("/delete_the_existing_note") or path.startswith("/get_notes"):
        if token and token in tokens:
            return None
        else:
            return "401 UNAUTHORIZED", b"UNAUTHORIZED"

    return None
    
app.use(logging_middleware)
app.use(auth_middleware)


@app.route("/get_single_note/{USER_ID}/posts/{POST_ID}", methods=["GET"])
def get_User_notes(req):
    User_ID = int(req.path_params[0])
    POST_ID = int(req.path_params[1])

    if User_ID in all_notes and POST_ID in all_notes[User_ID]:
        data = all_notes[User_ID][POST_ID]
        json_string = json.dumps(data)
        return "200 OK", json_string.encode("utf8")
    else : 
        return "404 NOT FOUND" , b"ID not exist"
    

@app.route("/get_notes", methods=["GET"])
def get_notes(req):
    data = all_notes
    json_string = json.dumps(data)
    return "200 OK", json_string.encode("utf8")


@app.route("/add_fresh_note/{USER_ID}/posts/{POST_ID}", methods=["POST"])
def add_new_note(req):
    User_ID = int(req.path_params[0])
    POST_ID = int(req.path_params[1])
    
    cl = req.content_length
    wi = req.wsgi_input
    request_content_type = req.content_type

    if cl and wi:
        try:
            data = wi.read(int(cl))

            if request_content_type == "application/json":
                note = json.loads(data)
                
                if not isinstance(note, dict):
                    return "400 BAD REQUEST", b"BAD REQUEST"
                
                title = note.get("title")
                content = note.get("content")

                if not title:
                    return "400 BAD REQUEST", b"TITLE IS MISSING"
                
                if not content:
                    note["content"] = None

                note_content = {"title": title, "content": content}

                if User_ID not in all_notes:
                    all_notes[User_ID] = {}
                    
                all_notes[User_ID][POST_ID] = note_content

                return "200 OK", b"NOTES ADD SUCCESSFULLY"
            else:
                return "415 Unsupported Media Type", b"Unsupported Media Type"

        except json.JSONDecodeError:
            return "400 Bad Request", b"Invalid JSON received"
    else:
        return "400 Bad Request", b"Request body is empty"


@app.route("/update_the_existing_note/{USER_ID}/posts/{POST_ID}", methods=["PUT"])
def update_note(req):
    User_ID = int(req.path_params[0])
    POST_ID = int(req.path_params[1])
    
    cl = req.content_length
    wi = req.wsgi_input
    request_content_type = req.content_type

    if cl and wi:
        try: 
            data = wi.read(int(cl))

            if request_content_type == "application/json":
                note = json.loads(data)

                if not isinstance(note, dict):
                    return "400 BAD REQUEST", b"BAD REQUEST"
                
                title = note.get("title")
                content = note.get("content")

                if not title:
                    return "400 BAD REQUEST", b"TITLE IS MISSING"
                
                if not content:
                    note["content"] = None

                if User_ID in all_notes and POST_ID in all_notes[User_ID]:
                    note_content = {"title": title, "content": content}
                    all_notes[User_ID][POST_ID] = note_content
                    return "200 OK", b"NOTE UPDATE SUCCESSFULLY"
                else: 
                    return "404 NOT FOUND", b"NOTE NOT FOUND"
            else:
                return "415 Unsupported Media Type", b"Unsupported Media Type"

        except json.JSONDecodeError:
            return "400 Bad Request", b"Invalid JSON received"
    else:
        return "400 Bad Request", b"Request body is empty"


@app.route("/delete_the_existing_note/{USER_ID}/posts/{POST_ID}", methods=["DELETE"])
def delete_note(req):
    User_ID = int(req.path_params[0])
    POST_ID = int(req.path_params[1])

    if User_ID in all_notes and POST_ID in all_notes[User_ID] :
        del all_notes[User_ID][POST_ID]
        return "200 OK", b"NOTE deleted SUCCESSFULLY"
    else : 
        return "404 NOT FOUND", b"NOTE NOT FOUND"


users = {}

@app.route("/register" , methods = ["POST"])
def register(req) : 
    cl = req.content_length
    wi = req.wsgi_input
    request_content_type = req.content_type

    if cl and wi : 
        try : 
            data = wi.read(int(cl))
            if request_content_type == "application/json":
                data = json.loads(data)

                if not isinstance(data , dict):
                    return "400 BAD REQUEST" , b"BAD REQUEST"
                
                username = data.get("username")
                password = data.get("password")
                
                if not username : 
                    return "400 BAD REQUEST" , b"USERNAME IS MISSING"
                
                if not password: 
                    return "400 BAD REQUEST" , b"PASSWORD IS MISSING"

                credentials = {"password" : password , "token" : None}
                users[username] = credentials

                return "200 OK" , b"REGISTRATION SUCCESSFULLY DONE "

            else:
                return "415 Unsupported Media Type", b"Unsupported Media Type"

        except json.JSONDecodeError:
            return "400 Bad Request", b"Invalid JSON received"
    else:
        return "400 Bad Request", b"Request body is empty"


@app.route("/show_users" , methods = [ "GET"])
def show_user(req):
    data = users
    json_string = json.dumps(data)
    return "200 OK", json_string.encode("utf8")


tokens = {}

@app.route("/login" , methods = ["POST"])
def login_user(req):
    cl = req.content_length
    wi = req.wsgi_input
    request_content_type = req.content_type

    if cl and wi :
        try : 
            data = wi.read(int(cl))
            if request_content_type == "application/json":
                data = json.loads(data)

                if not isinstance(data, dict):
                    return "400 BAD REQUEST", b"BAD REQUEST"
                
                username = data.get("username")
                password = data.get("password")
                
                if not username : 
                    return "400 BAD REQUEST" , b"BAD REQUEST"
                if not password: 
                    return "400 BAD REQUEST" , b"BAD REQUEST"

                if users.get(username) and users[username]["password"] == password:
                    token = ''.join(random.choices(string.ascii_letters + string.digits, k=10))
                    tokens[token] = username
                    return "200 OK", f"LOGIN SUCCESSFUL your token is {token}".encode("utf8")
                else :
                    return "401 Unauthorized", b"LOGIN FAILED"
            else:
                return "415 Unsupported Media Type", b"Unsupported Media Type"               

        except json.JSONDecodeError :
            return "400 BAD REQUEST" , b"INVALID JSON"
        
    else:
        return "400 BAD REQUEST", b"Request body is empty"