def parse_text(text):
	lower = "abcdefghijklmnopqrstuvwxyz"
	upper = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
	result = ""
	index = 0
	while index < len(text):
		if (index == 0 or text[index - 1] == "\n") and text[index] == "#":
			count = 0
			while index + count < len(text) and text[index + count] == "#":
				count += 1
			if count < 3 and index + count < len(text) and text[index + count] == " ":
				start = index + count + 1
				end = start
				while end < len(text) and text[end] != "\n":
					end += 1
				length = end - start
				while start < end:
					character = text[start]
					letter = 0
					while count == 1 and letter < 26 and character != lower[letter]:
						letter += 1
					result += upper[letter] if count == 1 and letter < 26 else character
					start += 1
				result += "\n"
				underline = "=" if count == 1 else "-"
				while length > 0:
					result += underline
					length -= 1
				index = end
				if index < len(text):
					result += "\n"
					index += 1
				continue
		result += text[index]
		index += 1
	return result
if __name__ == "__main__":
    test1 = "# Main Title\nContent here\n## Subsection"
    test2 = "Text before\n# Header in middle\nText after" 
    test3 = "### This should remain unchanged"
    test4 = "#### Also unchanged\n# But this gets formatted"
    print(parse_text(test1))
    print(parse_text(test2))
    print(parse_text(test3))
    print(parse_text(test4))
