# Candidate Data Transformer - Design Document

## 1. Overview

The Candidate Data Transformer is a modular backend pipeline that consolidates candidate information from multiple sources into a single, normalized candidate profile.

The system is designed with extensibility, maintainability, and testability in mind. Each processing stage is isolated behind a dedicated component, making it straightforward to introduce new data sources, normalization rules, or output formats without affecting the rest of the pipeline.

---

# 2. Objectives

The project aims to:

- Parse candidate information from multiple sources
- Normalize inconsistent data formats
- Merge duplicate information into a unified profile
- Track provenance for every transformed field
- Produce configurable output
- Provide automated tests for every module

---

# 3. High-Level Architecture

```

CSV Input
│
▼
CSV Parser

GitHub Profile
│
▼
GitHub Parser
│
▼
Candidate Models
│
▼
Candidate Merger
│
▼
Candidate Validator
│
▼
Projector
│
▼
JSON Output

```
---

# 4. Components

## 4.1 Parsers

Implemented:

- CSV Parser
- GitHub Profile Parser

Responsibilities:

- Read raw input
- Populate Candidate model
- Preserve original values
- Record provenance

No normalization is performed during parsing.

---

## 4.2 Candidate Model

The Candidate model is implemented using Pydantic and acts as the canonical schema throughout the pipeline.

It contains:

- Personal information
- Contact information
- Skills
- Experience
- Education
- Links
- Provenance
- Overall confidence

Using a single schema reduces duplication and simplifies communication between modules.

---

## 4.3 Normalizers

Normalization is intentionally isolated from parsing.

Current normalizers include:

- Email Normalizer
- Phone Normalizer
- Skill Normalizer
- Date Normalizer

Separating parsing and normalization keeps each module focused and easier to maintain.

---

## 4.4 Candidate Merger

The merger combines information from multiple candidate sources.

Current strategy:

### Strings

First non-empty value.

### Emails

Union with duplicate removal.

### Phones

Union with duplicate removal.

### Skills

Merge by skill name.

Increase confidence for duplicate skills.

Combine source lists.

### Experience

Merge while removing exact duplicates.

### Education

Merge while removing exact duplicates.

### Provenance

Append all provenance records.

### Confidence

Computed using:

- Number of contributing sources
- Number of populated fields

---

## 4.5 Validator

The validator applies all normalization rules to the merged candidate.

Responsibilities include:

- Remove invalid emails
- Remove invalid phone numbers
- Normalize dates
- Normalize skill aliases

The validator never mutates the original candidate object.

---

## 4.6 Projector

The projector converts the internal Candidate model into configurable JSON.

Supported features:

- Field selection
- Field renaming
- Missing field handling
- Optional confidence removal

This allows different downstream systems to receive different output formats.

---

# 5. Provenance Tracking

Every transformed field stores:

- Original source
- Raw value
- Target field

This provides traceability and makes debugging easier.

Example:

```text
Field:
emails

Source:
csv

Raw Value:
JOHN@EXAMPLE.COM
```

---

# 6. Testing Strategy

The project follows a unit-testing approach.

Each module is tested independently.

Covered areas include:

- Parsing
- Normalization
- Merging
- Projection
- Validation
- End-to-end pipeline

The project currently includes **114 automated tests**, all passing.

---

# 7. Design Decisions

## Why Pydantic?

- Type safety
- Clear schema definition
- Easy serialization
- Validation support

---

## Why a Pipeline?

Breaking processing into stages improves:

- Readability
- Maintainability
- Extensibility
- Testability

---

## Why Separate Normalization?

Parsing should preserve raw data.

Normalization should be an independent concern.

This separation improves flexibility and auditability.

---

# 8. Assumptions

For this assignment, all provided inputs are assumed to represent the same candidate.

In a production environment, an entity resolution stage would first identify which records belong together before merging.

---

# 9. Limitations

Current implementation does not include:

- Entity resolution
- Database persistence
- REST API
- Authentication
- Distributed processing
- Real-time ingestion

These were intentionally left out to keep the assignment focused on data transformation.

---

# 10. Future Enhancements

Potential improvements include:

- FastAPI service
- PostgreSQL or MongoDB persistence
- Docker deployment
- CI/CD pipeline
- Additional parsers
- Configurable parser mappings
- Machine learning based confidence scoring
- Parallel processing for large datasets

---

# 11. Conclusion

The project demonstrates a clean and modular approach to transforming heterogeneous candidate data into a unified profile.

The architecture emphasizes maintainability, extensibility, and testability while remaining simple enough to understand and extend for future production use.