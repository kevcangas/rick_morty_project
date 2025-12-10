# Rick and Morty ETL

This project extracts data from **https://rickandmortyapi.com/api/character**. Once the data is ingested, with Pandas, the data is filtered to only obtain the human characters and send it to a S3 bucket (in this case we use Minio).

### How to run it

On the project folder execute the following:

```bash
docker compose up
```