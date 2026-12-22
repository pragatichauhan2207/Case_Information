# Case Information: Indian High Court Judgment Portal

Search, explore and understand judgments from India's 25 High Courts in one place.

> **Project status:** this README describes the integrated app being built. The existing code is a Flask portal for the Sikkim High Court. Features and setup steps below are the target design and will work once built.

## Contents

- [Features](#features)
- [Architecture](#architecture)
- [How a request works](#how-a-request-works)
- [Tech stack](#tech-stack)
- [Data source](#data-source)
- [Database design](#database-design)
- [API](#api)
- [Project structure](#project-structure)
- [Setup](#setup)
- [Loading and updating data](#loading-and-updating-data)
- [Roadmap](#roadmap)
- [Limitations](#limitations)
- [Attribution and disclaimer](#attribution-and-disclaimer)

## Features

- **Multi-court search:** filter by High Court, bench, judge, year and outcome.
- **Plain-language search:** an LLM turns a question such as "land cases in Sikkim from 2023" into search filters.
- **Case pages:** case details, plus the judgment PDF and its text.
- **Dashboards:** case counts by court, year, judge and disposal outcome.
- **Summaries and Q&A:** answers built from the judgment text, with sources shown.
