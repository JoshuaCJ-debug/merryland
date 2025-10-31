#!/usr/bin/env python3
"""
Main entry point for the Flask application.
"""
from app import create_app
from app.config import Config

# Create app instance
app = create_app()

if __name__ == '__main__':
    # Get config
    config = Config()
    
    # Get server settings
    host = getattr(config, 'HOST', '127.0.0.1')
    port = getattr(config, 'PORT', 5000)
    debug = getattr(config, 'DEBUG', False)
    
    print(f"Starting server on http://{host}:{port}")
    app.run(host=host, port=port, debug=bool(debug))
