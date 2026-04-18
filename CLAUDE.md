# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Occasion Song Generator is an AI-powered application that generates songs for occasions (e.g. birthdays, anniversaries). It is bootstrapped from Google AI Studio and targets the Gemini API as its AI backend.

## Current State

The repository is in its initial bootstrapping phase — only a `README.md` exists. No source code, build tooling, package manager configuration, or tests have been added yet.

## Architecture Intent

Based on the project name and AI Studio origin:
- The core feature is generating occasion-specific song lyrics/content via the Gemini API.
- AI Studio projects typically export as web apps (HTML/JS/CSS) or Node.js backends; the stack should be confirmed once scaffolding is added.

## Getting Started (Once Code Is Added)

When source files are committed, update this section with:
- How to install dependencies
- How to set the Gemini API key (expected env var: likely `GEMINI_API_KEY` or `GOOGLE_API_KEY`)
- How to run the development server
- How to run tests and linting
