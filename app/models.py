from pydantic import BaseModel, Field, ConfigDict
from datetime import datetime
from typing import List, Optional, Union
from enum import Enum
import uuid

# Constants
MAX_TITLE_LENGTH = 200
MAX_INGREDIENTS = 50

class DifficultyLevel(str, Enum):
    EASY = "Easy"
    MEDIUM = "Medium" 
    HARD = "Hard"

class Recipe(BaseModel):
    model_config = ConfigDict(
        ser_json_encoders={
            datetime: lambda v: v.isoformat()
        }
    )
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    title: str 
    description: str
    ingredients: List[str]
    # Store instructions as a list of ordered steps
    instructions: List[str]
    tags: List[str] = Field(default_factory=list)
    difficulty: DifficultyLevel
    # Cuisine/region defaults to International for existing recipes but is freeform
    cuisine: str = Field(default="International", min_length=1)
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)



class RecipeCreate(BaseModel):
    title: str
    description: str
    ingredients: List[str]
    # Accept either a list of instruction steps or a single string
    instructions: Union[List[str], str]
    tags: List[str] = Field(default_factory=list)
    difficulty: DifficultyLevel
    # Cuisine/region is required and freeform (default provided)
    cuisine: str = Field(default="International", min_length=1)


class RecipeUpdate(BaseModel):
    title: str
    description: str
    ingredients: List[str]
    # Allow update payloads to provide instructions as list or string
    instructions: Union[List[str], str]
    tags: List[str]
    difficulty: DifficultyLevel
    cuisine: Optional[str]
