from app import create_app

app = create_app()

if __name__ == "__main__":
    # Development server only. Use a production server for deployment.
    app.run(debug=True)
