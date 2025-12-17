#!/usr/bin/env python3
"""
Generate a secure SECRET_KEY for Flask application
Use this key in your Render environment variables
"""
import secrets

print("=" * 60)
print("🔐 FLASK SECRET KEY GENERATOR")
print("=" * 60)
print()
print("Copy this secure key to your Render environment variables:")
print()
print(f"SECRET_KEY = {secrets.token_hex(32)}")
print()
print("=" * 60)
print("⚠️  Keep this key secret! Never commit it to Git!")
print("=" * 60)
