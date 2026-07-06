#!/usr/bin/env python3
"""Generate a reproducible synthetic dataset for development and benchmarking.

The generated examples are intentionally synthetic. They are useful for local
engineering tests and pipeline demonstrations, not for validating educational
fairness or real-world grading quality.
"""

from __future__ import annotations

import argparse
import csv
import random
from pathlib import Path

TOPICS = [
    {
        "question": "Explain why caching improves application performance.",
        "reference": "Caching stores frequently requested data in a faster layer, reducing repeated database queries, network calls, and response latency.",
        "keywords": ["caching", "database", "latency"],
        "correct": [
            "Caching keeps common data in a fast layer so services make fewer database calls and respond with lower latency.",
            "Frequently accessed results are stored temporarily, reducing repeated network and database work and improving response time.",
        ],
        "partial": [
            "Caching makes repeated requests faster by storing data.",
            "It can reduce some database queries.",
        ],
        "incorrect": [
            "Caching always encrypts every database record.",
            "It increases latency by forcing every request to query the database twice.",
        ],
    },
    {
        "question": "What is the purpose of a database index?",
        "reference": "A database index creates an auxiliary lookup structure that reduces the amount of data scanned when locating rows, improving read performance at the cost of storage and write overhead.",
        "keywords": ["index", "lookup", "read performance"],
        "correct": [
            "An index is a lookup structure that helps the database find rows without scanning the full table, improving reads while adding storage and write cost.",
            "Indexes speed up queries by organizing searchable values and row references, although inserts and updates become more expensive.",
        ],
        "partial": [
            "An index helps queries find records faster.",
            "It improves database reads but uses extra space.",
        ],
        "incorrect": [
            "An index compresses all network traffic between services.",
            "Indexes remove the need to store tables in a database.",
        ],
    },
    {
        "question": "Describe how retries and circuit breakers improve service resiliency.",
        "reference": "Retries recover from transient failures by repeating an operation with limits and backoff, while circuit breakers stop repeated calls to an unhealthy dependency and allow it time to recover.",
        "keywords": ["retries", "circuit breaker", "transient failures"],
        "correct": [
            "Retries handle temporary failures with bounded attempts and backoff, while circuit breakers prevent repeated calls to a failing dependency until it recovers.",
            "A retry can recover from a transient error, and a circuit breaker protects the system by failing fast when a dependency remains unhealthy.",
        ],
        "partial": [
            "Retries repeat failed requests and circuit breakers stop calls to broken services.",
            "They help services recover from errors.",
        ],
        "incorrect": [
            "Retries guarantee every request succeeds and circuit breakers permanently delete failing services.",
            "Circuit breakers are database indexes used to improve SQL joins.",
        ],
    },
    {
        "question": "Why are unit tests useful in software development?",
        "reference": "Unit tests validate isolated components, catch regressions early, document expected behavior, and make refactoring safer by providing rapid automated feedback.",
        "keywords": ["isolated", "regressions", "refactoring"],
        "correct": [
            "Unit tests check components in isolation, detect regressions quickly, describe expected behavior, and support safer refactoring.",
            "They provide fast automated feedback for small pieces of code and help prevent old defects from returning.",
        ],
        "partial": [
            "Unit tests verify small functions and catch bugs.",
            "They make code changes safer.",
        ],
        "incorrect": [
            "Unit tests replace all production monitoring and integration tests.",
            "They are used only to deploy servers to the cloud.",
        ],
    },
    {
        "question": "Explain horizontal scaling.",
        "reference": "Horizontal scaling increases capacity by adding more application or database instances and distributing traffic or data across them, rather than increasing resources on a single machine.",
        "keywords": ["instances", "traffic", "capacity"],
        "correct": [
            "Horizontal scaling adds more instances and balances traffic across them instead of making one server larger.",
            "Capacity grows by distributing workloads across additional machines or service replicas.",
        ],
        "partial": [
            "It adds more servers to handle demand.",
            "The workload is spread across machines.",
        ],
        "incorrect": [
            "Horizontal scaling means adding more memory to one server only.",
            "It removes all replicas and sends traffic to a single machine.",
        ],
    },
    {
        "question": "What does database normalization achieve?",
        "reference": "Database normalization organizes data into related tables to reduce redundancy, avoid update anomalies, and improve data integrity through well-defined relationships.",
        "keywords": ["redundancy", "integrity", "relationships"],
        "correct": [
            "Normalization separates related data into tables to reduce duplication, prevent anomalies, and preserve integrity.",
            "It structures tables and relationships so repeated data is minimized and updates remain consistent.",
        ],
        "partial": [
            "Normalization reduces duplicate database data.",
            "It organizes data into related tables.",
        ],
        "incorrect": [
            "Normalization duplicates every row to improve availability.",
            "It is a method for encrypting HTTP traffic.",
        ],
    },
    {
        "question": "What is the role of a message queue in a distributed system?",
        "reference": "A message queue decouples producers from consumers, buffers work, enables asynchronous processing, and supports retries when downstream services are temporarily unavailable.",
        "keywords": ["decouples", "asynchronous", "buffer"],
        "correct": [
            "A queue separates producers and consumers, buffers messages, and supports asynchronous processing and retry behavior.",
            "Message queues allow services to exchange work asynchronously without requiring both sides to be available at the same time.",
        ],
        "partial": [
            "A queue stores messages for later processing.",
            "It helps services communicate asynchronously.",
        ],
        "incorrect": [
            "A queue forces every service to run in the same process.",
            "It is used only to render frontend stylesheets.",
        ],
    },
    {
        "question": "Explain the difference between authentication and authorization.",
        "reference": "Authentication verifies who a user or service is, while authorization determines which resources and actions that identity is permitted to access.",
        "keywords": ["identity", "permissions", "access"],
        "correct": [
            "Authentication confirms identity; authorization checks the permissions and resources available to that identity.",
            "The first proves who you are, and the second decides what you are allowed to do.",
        ],
        "partial": [
            "Authentication checks a user and authorization controls access.",
            "One identifies the user and the other applies permissions.",
        ],
        "incorrect": [
            "Authentication and authorization both mean compressing database tables.",
            "Authorization verifies passwords while authentication assigns CPU resources.",
        ],
    },
    {
        "question": "Why is observability important for production systems?",
        "reference": "Observability uses logs, metrics, and traces to understand system behavior, detect failures, investigate root causes, and measure reliability in production.",
        "keywords": ["logs", "metrics", "traces"],
        "correct": [
            "Logs, metrics, and traces reveal how a system behaves, helping teams detect incidents and diagnose root causes.",
            "Observability provides evidence about production health and makes failures easier to investigate.",
        ],
        "partial": [
            "It helps teams monitor and debug production systems.",
            "Logs and metrics can show when a service fails.",
        ],
        "incorrect": [
            "Observability prevents the need for testing or backups.",
            "It is a frontend framework for creating animations.",
        ],
    },
    {
        "question": "What is idempotency in an API?",
        "reference": "An idempotent API operation can be repeated with the same input without producing additional unintended side effects beyond the first successful execution.",
        "keywords": ["repeated", "same input", "side effects"],
        "correct": [
            "An idempotent request can be repeated with the same input without causing extra side effects after the first success.",
            "Calling the operation multiple times has the same intended result as calling it once.",
        ],
        "partial": [
            "It means repeated requests should produce the same result.",
            "Idempotency protects against duplicate operations.",
        ],
        "incorrect": [
            "Idempotency requires every API request to return a random response.",
            "It means a database can never be updated.",
        ],
    },
]

FILLERS = ["In practice", "Generally", "From a systems perspective", "In production", "At a high level"]
ENDINGS = ["This improves reliability.", "This is useful at scale.", "This supports predictable behavior.", "This reduces unnecessary work."]


def mutate(text: str, rng: random.Random) -> str:
    result = text
    if rng.random() < 0.35:
        result = f"{rng.choice(FILLERS)}, {result[0].lower() + result[1:]}"
    if rng.random() < 0.25:
        result = f"{result} {rng.choice(ENDINGS)}"
    if rng.random() < 0.20:
        result = result.replace("improves", "enhances").replace("reduces", "decreases")
    return result


def generate_row(topic: dict, label: str, rng: random.Random, row_id: int) -> dict:
    answer = mutate(rng.choice(topic[label]), rng)
    return {
        "id": row_id,
        "question": topic["question"],
        "reference_answer": topic["reference"],
        "student_answer": answer,
        "rubric_keywords": "|".join(topic["keywords"]),
        "label": label,
        "source": "synthetic",
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--rows", type=int, default=10_000)
    parser.add_argument("--output", type=Path, default=Path("data/synthetic_answers.csv"))
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    rng = random.Random(args.seed)
    labels = ["incorrect", "partial", "correct"]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["id", "question", "reference_answer", "student_answer", "rubric_keywords", "label", "source"])
        writer.writeheader()
        for row_id in range(1, args.rows + 1):
            topic = rng.choice(TOPICS)
            label = labels[(row_id - 1) % len(labels)]
            writer.writerow(generate_row(topic, label, rng, row_id))
    print(f"Generated {args.rows:,} synthetic rows at {args.output}")


if __name__ == "__main__":
    main()
