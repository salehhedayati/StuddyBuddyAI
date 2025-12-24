from langchain_core.output_parsers import PydanticOutputParser
from studdybuddyai.models.question_schema import MCQQuestion, FillBlanksQuestion
from studdybuddyai.prompts.templates import mcq_prompt_template, fill_blank_prompt_template
from studdybuddyai.llm.ollama_client import get_ollama_client
from studdybuddyai.config.settings import settings
from studdybuddyai.common.custom_exception import CustomException
from studdybuddyai.common.logger import get_logger


class QuestionGenerator:
    def __init__(self):
        self.llm = get_ollama_client()
        self.logger=get_logger(self.__class__.__name__)

    def _retry_and_parse(self, prompt, parser, topic, difficulty):
        last_exception = None

        for attempt in range(settings.MAX_RETRIES):
            try:
                self.logger.info(f"Attempt {attempt + 1}: Generating question for {topic}")
                response = self.llm.invoke(prompt.format(topic=topic, difficulty=difficulty))
                parsed = parser.parse(response.content)
                self.logger.info("Successfully parsed the question")
                return parsed

            except Exception as e:
                last_exception = e
                self.logger.error(f"Attempt {attempt + 1} failed: {e}")

        # after all retries are exhausted
        raise CustomException(f"Generation failed after {settings.MAX_RETRIES} attempts",last_exception)
    def generate_mcq(self, topic: str, difficulty: str = 'medium') -> MCQQuestion:
        try:
            parser = PydanticOutputParser(pydantic_object=MCQQuestion)
            question = self._retry_and_parse(mcq_prompt_template, parser, topic, difficulty)

            if len(question.options) != 4 or question.correct_answer not in question.options:
                raise ValueError("Invalid MCQ Structure")

            self.logger.info(f"Generated a valid MCQ question")
            return question
        except Exception as e:
            self.logger.warning(f"Failed to generate a valid MCQ question: {str(e)}")
            raise CustomException(f"MCQ generation failed", e)

    def generate_fill_blank(self, topic: str, difficulty: str = 'medium') -> FillBlanksQuestion:
        try:
            parser = PydanticOutputParser(pydantic_object=FillBlanksQuestion)
            question = self._retry_and_parse(fill_blank_prompt_template, parser, topic, difficulty)

            if '___' not in question.question:
                raise ValueError("Fill in blanks should contain '___'")

            self.logger.info(f"Generated a valid Fill in Blanks Question")
            return question
        except Exception as e:
            self.logger.error(f"Failed to generate a valid Fill in Blanks Question: {str(e)}")
            raise CustomException(f"Fill in blanks generation failed", e)


