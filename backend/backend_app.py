from flask import Flask, jsonify, request
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # This will enable CORS for all routes

POSTS = [
    {"id": 1, "title": "First post", "content": "This is the first post."},
    {"id": 2, "title": "Second post", "content": "This is the second post."},
]


@app.route('/api/posts', methods=['GET'])
def get_posts():
    sort = request.args.get("sort", "")
    direction = request.args.get("direction", "")

    if sort == "" and direction == "":
        return jsonify(POSTS), 200

    if sort not in ["title", "content"]:
        return jsonify({"error": "Invalid sort field. Use 'title' or 'content'."}), 400

    if direction not in ["asc", "desc", ""]:
        return jsonify({"error": "Invalid direction. Use 'asc' or 'desc'."}), 400

    reverse = direction == "desc"

    sorted_posts = sorted(POSTS, key=lambda post: post[sort].lower(), reverse=reverse)

    return jsonify(sorted_posts), 200


@app.route('/api/posts', methods=['POST'])
def add_post():
    data = request.get_json()

    title_missing = "title" not in data or data["title"] == ""
    content_missing = "content" not in data or data["content"] == ""

    if title_missing and content_missing:
        return jsonify({"error": "title and content are required"}), 400

    if title_missing:
        return jsonify({"error": "title is required"}), 400

    if content_missing:
        return jsonify({"error": "content is required"}), 400

    # new_id = len(POSTS) + 1
    max_id = 0
    for post in POSTS:
        if post["id"] > max_id:
            max_id = post["id"]
    new_id = max_id + 1

    new_post = {
        "id": new_id,
        "title": data["title"],
        "content": data["content"]
    }

    POSTS.append(new_post)

    return jsonify(new_post), 201


def find_post_by_id(id):
    post = next((post for post in POSTS if post['id'] == id), None)
    return post


@app.route('/api/posts/<int:id>', methods=['PUT'])
def update_post(id):
    post = find_post_by_id(id)

    if post is None:
        return jsonify({"error": f"Post with id {id} was not found."}), 404

    new_data = request.get_json()

    if "title" in new_data and new_data["title"] != "":
        post["title"] = new_data["title"]

    if "content" in new_data and new_data["content"] != "":
        post["content"] = new_data["content"]

    post.update(new_data)

    return jsonify(post)


@app.route('/api/posts/<int:id>', methods=['DELETE'])
def delete_post(id):
    post = find_post_by_id(id)

    if post is None:
        return jsonify({"error": f"Post with id {id} was not found."}), 404

    POSTS.remove(post)

    return jsonify({"message": f"Post with id {id} has been deleted successfully."}), 200


@app.route('/api/posts/search', methods=['GET'])
def search_posts():
    title = request.args.get("title", "")
    content = request.args.get("content", "")

    results = []

    for post in POSTS:
        title_match = title != "" and title.lower() in post["title"].lower()
        content_match = content != "" and content.lower() in post["content"].lower()

        if title_match or content_match:
            results.append(post)

    return jsonify(results), 200


if __name__ == '__main__':
    app.run(host="0.0.0.0", port=5002, debug=True)
