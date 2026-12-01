from flask import Flask, jsonify, request

from app.calculator import add, apply_discount

app = Flask(__name__)


@app.get("/health")
def health():
    return jsonify(status="UP")


@app.get("/add")
def add_route():
    return jsonify(result=add(float(request.args["a"]), float(request.args["b"])))


@app.get("/discount")
def discount_route():
    try:
        price = float(request.args["price"])
        pct = float(request.args["pct"])
        return jsonify(result=apply_discount(price, pct))
    except ValueError as err:
        return jsonify(error=str(err)), 400
