*This project has been created as part of the 42 curriculum by grlemonn*

## Description

the goal of this project is to use constrained decoding
to make an llm (Qwen/Qwen3-0.6B) generate output that is valid json 100%

## Instructions

to run the program as it:
```bash
make run
```

to run it without using the Makefile
```bash
uv sync
uv run python3 -m src
```

for the flags you can pass:
```
uv run python -m src [--functions_definition <function_definition_file>] [--input <input_file>] [--output <output_file>]
```

if running on a campus' computer you may want to set the ENV variable: UV_CACHE_DIR=~/goinfre/.cache

## Resources

- [wiki page on constrained decoding](https://llmref.wiki/wiki/Constrained_decoding)
- [Trie wikipedia page](https://en.wikipedia.org/wiki/Trie)
- [finite state machine wikipedia page](https://en.wikipedia.org/wiki/Finite-state_machine)
- [hugging face repo for Qwen/Qwen3-0.6B](https://huggingface.co/Qwen/Qwen3-0.6B)
- [llm wikipedia page](https://en.wikipedia.org/wiki/Large_language_model)

no ai was used for the making of this project (besides Qwen/Qwen3-0.6B obviously)

## Algorithm explanation

the program first parses the arguments passed to the cli if there are some
then parses the different files to get the functions definition and the prompts
then for each prompt
the biggest part of the json is used without asking the llm because we would constrain it to only one choice anyway, if we ignore the spaces and tabulations which are meaningless anyway,
then to generate the name of the function, we give as an input to the llm the list of all the functions and their definitions as json
then the current state of the json which includes the prompt we then make a trie made of all the function names, we generate the logits for the next token
and set to -infinity all of those who don't match the trie we then select the most likely token and apply it until we get to the end of the string at which point we manually
continue to generate the json until the parameters
for which we apply a different strategy based on the expected type, because of the previous step we know the function name and it's expected parameters
- for the number it has to generate a number with an optional minus sign, a number of digits between 1 and 12 included before the dot, a dot then another number of digits between 1 and 12
we use a finite state machine implemented using the trie structure previously described
- for the string it can basically generate any token except if it doesn't fit the json strings requirements (double quotes, newlines, tabulations, etc must be escaped)
- for the boolean it can either generate true of false, yet again I used a trie to ensure that
once the outputs are generated, we just write it to a file

## Design decisions

- most of the time where only one character or sequence of character would be legal, I add that character without asking the llm because the constained decoding would generate the exact same thing anyway and the llm takes quite a lot of time to generate those tokens
- in the same vein, I don't ask the llm for the parameter names because the constrained decoding would force it to use the right parameters and all of them, the only change the llm could do is regarding their order but that change is meaningless
- the use of trie really facilitated the project as it allows to easily constrain the decoding when we know a limit set of fixed options (e.g. functions name, booleans) and has also been used to do finite state machine for the numbers
- uses final state machine, when generating a number, the first state is blank and point towards 10 options, the minus sign and the 9 possible digits (0 is not valid as a first digit), the minus sign redirects only towards the same 9 digits, and the 9 digits point towards a dot ('.') and the 10 possible following digits those 10 digits also points towards a dot and 10 digits and so on and so on for a maximum number of 12 times to avoid infinite generation, the '.' points towards the 10 digits and those 10 digits points towards the 10 digits and the final character indicating the end of the generation (those digits points to the same thing and like before it's limited to 12 to protect from infinite generation)

## Performance analysis

not asking the llm to generate probability for every token when the next token is forced allows to win a lot of time
due to the constrained decoding we know that 100% of the time the json will be valid, the function name be of one that exist and the different arguments are present and of the right type
however constrained decoding doesn't protect from hallucinating and as such the llm can still generate wrong value but they will be of the right type and right format
the current implementation is able to correctly generate the output for every prompt given as input by the subject and should be able to adapt pretty well to new functions and prompts

## Challenges faced

- importing the llm module takes a lot of time (around 30 seconds for a computer on the campus) which makes testing really slow and annoying
- at some point I was constraining too much the token choice of the ai which made the right answer unavailable and dumb answers available which was hard to know due to the nature of llms
- the library was also annoying to use and it was hard to quickly figure out how the different functions work between each others
- boredom when doing docstrings and this readme, it's really challenging

## Testing strategy

for the testing I made a simple python script (src/tester.py) which reads the output file
then by calling the implementation of the functions I did and giving it the parameters I check whether the result is the expected one
this allows for multiple right answers for the regex where for example [0-9]+ and \\d+ could both be valid

## Example usage

to run the program as it:
```bash
make run
```

to run it without using the Makefile
```bash
uv sync
uv run python3 -m src
```

to run it while using the flags
```
uv run python -m src
    --functions_definition data/input/functions_definition.json
    --input data/input/function_calling_tests.json
    --output data/output/function_calls.json
```
