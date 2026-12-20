class TextEditor:
    def __init__(self):
        self.text = ""
        self.undo_stack = []  
        self.redo_stack = []

    def write(self, new_text):
        self.text += new_text
        self.undo_stack.append(('write', new_text))
        self.redo_stack.clear()  

    def delete(self, n_chars):
        if n_chars <= 0 or not self.text:
            return
        deleted_text = self.text[-n_chars:]
        self.text = self.text[:-n_chars]
        self.undo_stack.append(('delete', deleted_text))
        self.redo_stack.clear()

    def undo(self):
        if not self.undo_stack:
            print("Nothing to undo.")
            return
        action, data = self.undo_stack.pop()
        if action == 'write':
            self.text = self.text[:-len(data)]
        elif action == 'delete':
            self.text += data
        self.redo_stack.append((action, data))

    def redo(self):
        if not self.redo_stack:
            print("Nothing to redo.")
            return
        action, data = self.redo_stack.pop()
        if action == 'write':
            self.text += data
        elif action == 'delete':
            self.text = self.text[:-len(data)]
        self.undo_stack.append((action, data))

    def display(self):
        print(f"Current Document: '{self.text}'")

editor = TextEditor()
editor.write("Hello ")
editor.write("World!")
editor.display()

editor.delete(6)
editor.display() 

editor.undo()
editor.display()       

editor.redo()
editor.display()        
