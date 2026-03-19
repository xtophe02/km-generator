"""Data validation module."""

import json
import logging
from typing import List, Dict, Any, Union
import openai
from utils.api_tracker import APITracker
import pandas as pd
import time

logger = logging.getLogger(__name__)


class DataValidator:
    """Validate data using OpenAI."""

    def __init__(self, model: str, api_tracker):
        """Initialize validator."""
        self.model = model
        self.api_tracker = api_tracker

    def validate_code_sites(self, data: List[Dict[str, Any]]) -> List[Dict[str, str]]:
        """Validate code sites data using OpenAI."""
        try:
            # Log the input data for debugging
            logger.info(f"Validating {len(data)} records")
            logger.debug(f"Input data: {json.dumps(data[:2])}")  # Log first 2 records

            # Prepare the prompt
            prompt = self._prepare_validation_prompt(data)

            # Call OpenAI
            self.api_tracker.increment_openai()
            response = openai.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": """You are a data validator. 
                    Your task is to validate and clean code sites data.
                    You must return a valid JSON array containing only objects with 'code' and 'address' fields.
                    Example response format: [{"code": "ABC123", "address": "123 Main St"}]""",
                    },
                    {"role": "user", "content": prompt},
                ],
                # temperature=0,  # gpt-5-mini doesn't support temperature=0
                response_format={"type": "json_object"},
            )

            # Log the raw response for debugging
            logger.debug(f"OpenAI response: {response}")

            # Extract and parse the response
            if not response.choices:
                raise ValueError("Empty response from OpenAI")

            content = response.choices[0].message.content.strip()
            logger.debug(f"Response content: {content}")

            try:
                # Try to parse the JSON response
                response_data = json.loads(content)

                # Extract the records array (might be nested in a data field)
                if isinstance(response_data, dict) and "data" in response_data:
                    validated_data = response_data["data"]
                elif isinstance(response_data, dict) and "records" in response_data:
                    validated_data = response_data["records"]
                else:
                    validated_data = response_data

                # Ensure we have a list
                if not isinstance(validated_data, list):
                    raise ValueError("Response is not a list")

                # Validate the structure of each record
                for record in validated_data:
                    if (
                        not isinstance(record, dict)
                        or "code" not in record
                        or "address" not in record
                    ):
                        raise ValueError("Invalid record structure in response")

                logger.info(f"Successfully validated {len(validated_data)} records")
                return validated_data

            except json.JSONDecodeError as e:
                logger.error(f"JSON parsing error: {e}")
                logger.error(f"Failed content: {content}")
                raise ValueError(f"Failed to parse OpenAI response: {str(e)}")

        except Exception as e:
            logger.error(f"Validation error: {str(e)}", exc_info=True)
            raise ValueError(f"Validation failed: {str(e)}")

    def _prepare_validation_prompt(self, data: List[Dict[str, Any]]) -> str:
        """Prepare the validation prompt."""
        example_response = {
            "data": [
                {"code": "ABC123", "address": "123 Main St"},
                {"code": "XYZ789", "address": "456 Oak Ave"},
            ]
        }

        return f"""
        Validate and clean the following code sites data, ensuring each record has valid 'code' and 'address' fields.
        Return the validated data in this exact format: {json.dumps(example_response)}

        Input data to validate:
        {json.dumps(data)}
        
        Requirements:
        1. Each record must have 'code' and 'address' fields
        2. 'code' should be a non-empty string
        3. 'address' should be a valid address string
        4. Remove any invalid records
        5. Return the data in the exact format shown above
        """

    def validate_consultant_data(
        self, data: List[Dict]
    ) -> List[Dict[str, Union[str, float]]]:
        """Validate and extract consultant data using OpenAI."""
        try:
            # Convert data to JSON-serializable format
            clean_data = []
            for record in data:
                clean_record = {}
                for key, value in record.items():
                    if pd.api.types.is_datetime64_any_dtype(type(value)):
                        clean_record[key] = value.strftime("%Y-%m-%d")
                    elif pd.api.types.is_number(value):
                        clean_record[key] = float(value)
                    else:
                        clean_record[key] = str(value)
                clean_data.append(clean_record)

            # Process data in smaller batches to avoid token limits
            BATCH_SIZE = 10
            all_validated_data = []

            total_batches = (len(clean_data) + BATCH_SIZE - 1) // BATCH_SIZE

            for i in range(0, len(clean_data), BATCH_SIZE):
                batch = clean_data[i : i + BATCH_SIZE]
                batch_num = i // BATCH_SIZE + 1

                try:
                    # Call OpenAI for this batch
                    self.api_tracker.increment_openai()
                    response = openai.chat.completions.create(
                        model=self.model,
                        messages=[
                            {
                                "role": "system",
                                "content": """You are a data extractor that returns responses in JSON format.
                            Your task is to extract worker names, their corresponding amounts, and effective dates.
                            - The 'Worker' column contains the consultant name
                            - The 'Amount' or 'Mileage Amount' column contains the kilometers
                            - The 'Effective date' column contains the date (keep as-is)
                            - Include ALL records in the output
                            Return in format: {"data": [{"name": "<name>", "kilometers": <number>, "date": "<date>"}]}""",
                            },
                            {
                                "role": "user",
                                "content": f"""
                            Extract ALL consultant data from these records:
                            {json.dumps(batch)}

                            Requirements:
                            1. Extract name from 'Worker' column
                            2. Extract kilometers from 'Amount' or 'Mileage Amount' column
                            3. Extract date from 'Effective date' column (keep the value as-is)
                            4. Include ALL records, do not skip any
                            5. Convert all amounts to numbers
                            6. Keep original names exactly as they appear
                            """,
                            },
                        ],
                        # temperature=0,
                        response_format={"type": "json_object"},
                    )

                    # Parse response
                    content = response.choices[0].message.content.strip()
                    response_data = json.loads(content)

                    if isinstance(response_data, dict) and "data" in response_data:
                        batch_validated = []
                        for record in response_data["data"]:
                            entry = {
                                "consultant_name": record["name"],
                                "total_kilometers": float(record["kilometers"]),
                            }
                            if "date" in record and record["date"]:
                                entry["effective_date"] = str(record["date"])
                            batch_validated.append(entry)
                        all_validated_data.extend(batch_validated)

                        logger.info(
                            f"Batch {batch_num}/{total_batches}: Validated {len(batch_validated)} of {len(batch)} records"
                        )

                except Exception as batch_error:
                    logger.error(
                        f"Failed to process batch {batch_num}: {str(batch_error)}"
                    )
                    continue

            # Log validation results
            logger.info(
                f"Total records validated: {len(all_validated_data)} out of {len(data)}"
            )

            # Verify we have all records
            if len(all_validated_data) != len(data):
                logger.warning(
                    f"Missing {len(data) - len(all_validated_data)} records from validation"
                )

            return all_validated_data

        except Exception as e:
            logger.error(f"Validation error: {str(e)}", exc_info=True)
            raise ValueError(f"Validation failed: {str(e)}")
