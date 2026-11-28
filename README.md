# 🚀 Mini Web Framework (Python)

A custom, lightweight web framework built from scratch in Python to understand the internal workings of frameworks like Flask and Django. This project handles HTTP requests, dynamic routing, middleware, and basic authentication without relying on any external web framework.

## ✨ Features

*   **WSGI Application:** Built directly on top of Python's WSGI standard (`wsgiref`).
*   **Dynamic Routing:** Custom decorator (`@app.route`) to register routes.
*   **Regex Path Matching:** Converts routes like `/{USER_ID}/posts/{POST_ID}` into regex patterns to extract dynamic parameters.
*   **Request Object:** Encapsulates `path_params`, `content_length`, `wsgi_input`, and `query_string` into a single object for cleaner handlers.
*   **Full CRUD Operations:** Supports `GET`, `POST`, `PUT`, and `DELETE` methods.
*   **In-Memory Database:** Uses a nested Python dictionary (`all_notes[USER_ID][POST_ID]`) to store data.
*   **Middleware System:** Custom middleware support (`app.use()`) to intercept requests.
*   **Basic Authentication:** Includes user registration, login (token generation), and token verification middleware.

## 🏗️ Architecture & Request Flow

The framework follows the standard WSGI flow:

`Browser` ➔ `WSGI Server (wsgiref)` ➔ `application(environ, start_response)` ➔ `Middleware` ➔ `Handler Function` ➔ `WSGI Server` ➔ `Browser`

1.  **Browser** sends an HTTP request.
2.  **WSGI Server** captures it and creates the `environ` dictionary.
3.  **application()** is called, which matches the route using regex.
4.  A **Request Object** is created with all necessary data.
5.  **Middleware** runs (e.g., logging, auth check).
6.  If allowed, the **Handler** executes and returns `(status, bytes)`.
7.  The framework packs the response into WSGI standard format and sends it back to the browser.

## 🛠️ How It Works (Under the Hood)

*   **JSON & Bytes Conversion:** 
    Python dictionaries cannot travel over the network. So, data is converted into JSON strings (universal format) using `json.dumps()`, and then encoded into bytes using `.encode("utf-8")` because the network only understands raw bytes.
*   **Regex Route Matching:** 
    Routes like `/users/{USER_ID}` are dynamically converted into `^/users/(\d+)$`. When a request arrives, `pattern.match(path)` extracts the parameters.
*   **Middleware:** 
    Functions that run *before* the request reaches the handler. If a middleware returns `None`, the request proceeds. If it returns a response (like `401 Unauthorized`), the request is blocked.

## 🚀 How to Run

1. Clone the repository.
2. Ensure you have Python 3.x installed.
3. Run the WSGI server:
   ```bash
   python server.py