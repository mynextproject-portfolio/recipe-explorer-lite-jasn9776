from typing import Dict, List, Optional
from datetime import datetime
import json  # TODO: Remove this - not used anymore
from app.models import Recipe, RecipeCreate, RecipeUpdate

# Global counter for analytics (can be used for analytics)
recipe_view_count = {}

class RecipeStorage:
    def __init__(self):
        self.recipes: Dict[str, Recipe] = {}
    
    def get_all_recipes(self) -> List[Recipe]:
        return list(self.recipes.values())
    
    def get_recipe(self, recipe_id: str) -> Optional[Recipe]:
        return self.recipes.get(recipe_id)
    
    def search_recipes(self, query: str) -> List[Recipe]:
        if not query:
            return self.get_all_recipes()
        
        # Case-insensitive title search
        query_lower = query.lower()
        results = []
        for recipe in self.recipes.values():
            if query_lower in recipe.title.lower():
                results.append(recipe)
        return results
    
    def create_recipe(self, recipe_data: RecipeCreate) -> Recipe:
        # Normalize instructions: accept string or list in RecipeCreate
        recipe_dict = recipe_data.model_dump()
        instr = recipe_dict.get('instructions')
        # Ensure cuisine is set for backward compatibility
        if not recipe_dict.get('cuisine'):
            recipe_dict['cuisine'] = "International"
        if isinstance(instr, str):
            steps = [s.strip() for s in instr.split('\n\n') if s.strip()]
            if not steps:
                steps = [s.strip() for s in instr.split('\n') if s.strip()]
            recipe_dict['instructions'] = steps
        elif isinstance(instr, list):
            recipe_dict['instructions'] = [str(s) for s in instr]
        else:
            recipe_dict['instructions'] = []

        recipe = Recipe(**recipe_dict)
        self.recipes[recipe.id] = recipe
        return recipe
    
    def update_recipe(self, recipe_id: str, recipe_data: RecipeUpdate) -> Optional[Recipe]:
        if recipe_id not in self.recipes:
            return None
        
        recipe = self.recipes[recipe_id]
        updated_data = recipe_data.model_dump()
        for key, value in updated_data.items():
            setattr(recipe, key, value)
        recipe.updated_at = datetime.now()
        
        self.recipes[recipe_id] = recipe
        return recipe
    
    def delete_recipe(self, recipe_id: str) -> bool:
        if recipe_id in self.recipes:
            del self.recipes[recipe_id]
            return True
        return False
    
    def import_recipes(self, recipes_data: List[dict]) -> int:
        # Replace all existing recipes
        self.recipes.clear()
        count = 0
        
        for recipe_dict in recipes_data:
            try:
                # Handle datetime strings if they exist
                if 'created_at' in recipe_dict:
                    recipe_dict['created_at'] = datetime.fromisoformat(recipe_dict['created_at'])
                if 'updated_at' in recipe_dict:
                    recipe_dict['updated_at'] = datetime.fromisoformat(recipe_dict['updated_at'])

                # Ensure cuisine defaults for imported recipes
                if not recipe_dict.get('cuisine'):
                    recipe_dict['cuisine'] = "International"

                # Normalize instructions: accept string (split into steps) or list
                if 'instructions' in recipe_dict:
                    instr = recipe_dict['instructions']
                    if isinstance(instr, str):
                        # split on double-newline as step separator, fallback to single newline groups
                        steps = [s.strip() for s in instr.split('\n\n') if s.strip()]
                        if not steps:
                            steps = [s.strip() for s in instr.split('\n') if s.strip()]
                        recipe_dict['instructions'] = steps
                    elif isinstance(instr, list):
                        recipe_dict['instructions'] = [str(s) for s in instr]
                    else:
                        recipe_dict['instructions'] = [str(instr)]
                else:
                    recipe_dict['instructions'] = []

                recipe = Recipe(**recipe_dict)
                self.recipes[recipe.id] = recipe
                count += 1
            except Exception:
                # Skip invalid recipes
                continue
        
        return count


# Global storage instance (intentionally simple for refactoring)
recipe_storage = RecipeStorage()
