# common/validation_pipe.py
from fastapi import HTTPException
from pydantic import BaseModel, ValidationError

from pynest import Pipe, PipeMetadata


class ValidationPipe(Pipe):
    async def transform(self, value, metadata: PipeMetadata):
        model = metadata.annotation

        # Leave normal parameters, such as str or int, alone.
        if not isinstance(model, type) or not issubclass(model, BaseModel):
            return value

        try:
            return model.model_validate(value)
        except ValidationError as exc:
            raise HTTPException(
                status_code=422,
                detail=exc.errors(include_url=False),
            ) from exc