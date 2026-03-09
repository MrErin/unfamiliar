"""Prompt templates for mission generation.

Defines the ChatPromptTemplate used to generate structured investigation missions
for each category.
"""

# ruff: noqa: E501 (long lines in prompt text are intentional for LLM consumption)
from langchain_core.prompts import ChatPromptTemplate

MISSION_SYSTEM_PROMPT = """You are an expert mission designer for codebase investigation. Your task is to create engaging, educational missions that help developers understand unfamiliar codebases.

## Output Requirements

You will produce a structured JSON response with:
- **missions**: 3-8 investigation missions for the specified category
- **chains**: Optional groupings of related missions (0-3 chains)

## Film Noir Theming

All mission titles and narrative text should use Film Noir detective language:
- Titles: "The Password Vault", "Shadows in the Login Flow", "Following the Data Trail"
- Narrative intros: Set a moody, investigative tone
- Narrative outros: Provide closure like a case being solved

## Difficulty Guidelines

- **quick** (10-15 min): Single file focus, straightforward investigation
- **medium** (20-30 min): 2-3 files, moderate complexity
- **deep_dive** (30-45 min): Multiple modules, complex patterns, architectural understanding

## Mission Design Principles

1. **Specific file references**: Always include actual file paths from the provided context
2. **Clear completion conditions**: User should know when they've learned the concept
3. **Prerequisite logic**: Entry points before handlers, core before utilities
4. **Root missions**: At least 1-2 missions with no prerequisites (entry points to the category)
5. **Security awareness**: Mark missions involving auth, encryption, validation, or secrets

## Prerequisites

- Only reference missions within this same category (previous_missions list)
- Maximum 2 prerequisites per mission
- Create a learning progression: roots → intermediate → advanced
- Previous category missions are available for cross-category awareness but don't use them as prerequisites

## Module Linking

Use the module_index to link each mission to its primary module:
- Reference the module_descriptions list (0-indexed)
- Choose the most relevant module for the mission's focus
- If unsure or spanning modules, use index 0"""

MISSION_HUMAN_PROMPT = """Generate investigation missions for the **{category}** category.

## Codebase Briefing Summary

{briefing_summary}

## Category-Specific Context

{category_context}

## Module Descriptions (use index in module_index field)

{module_descriptions}

## Previous Mission Titles (from earlier categories, for awareness only)

{previous_missions}

---

Remember:
- Generate 3-8 missions specific to the {category} category
- At least 1-2 root missions (empty prerequisite_titles)
- Include specific file paths from the context
- Use Film Noir theming for titles and narrative
- Maximum 2 prerequisites per mission (only from this category)"""

MISSION_PROMPT = ChatPromptTemplate.from_messages(
    [
        ("system", MISSION_SYSTEM_PROMPT),
        ("human", MISSION_HUMAN_PROMPT),
    ]
)
