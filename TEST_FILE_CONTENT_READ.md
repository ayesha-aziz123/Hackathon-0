# Content Reading Test

I will test if the file content reader can properly read the test file:

```python
from watchers.filesystem_watcher import FilesystemWatcher

# Create a watcher instance
watcher = FilesystemWatcher()

# Test reading the file content directly
test_file_path = "./My_AI_Employee/watch_folder/simple_content_test.txt"
content = watcher._read_file_content(test_file_path)

print("File content read result:")
print(content)
```

Let me run this test: