# Set up Java

Installs Java (Amazon Corretto) for a job, usable from public and private repos in the org.
It leaves the runner's Maven settings file as it is.

```yaml
- uses: iomete/.github/actions/setup-java@main
  with:
    java-version: 17
    cache: maven # optional
```
