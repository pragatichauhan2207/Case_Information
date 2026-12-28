# Testing

| Level | Tool | What |
| --- | --- | --- |
| Unit | pytest | cleaning, query detection, status changes |
| Integration | pytest with a separate test database | routes, search, loading |
| External services | mocks | S3, LLM |
| Speed | script on a large sample | search under 0.3 s |

- A milestone is done only when its tests pass.
- Loading and processing are tested by running them twice.
- Every bug fix adds a test.
