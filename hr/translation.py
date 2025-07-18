from modeltranslation.translator import translator, TranslationOptions
from hr.models import Position, Department

class PositionTranslationOptions(TranslationOptions):
    fields = ('title', 'job_description',)

class DepartmentTranslationOptions(TranslationOptions):
    fields = ('name',)

translator.register(Position, PositionTranslationOptions)
translator.register(Department, DepartmentTranslationOptions)