from app.api.graph import allowed_file


class TestAllowedFile:
    def test_allowed_extensions(self):
        """Test valid file extensions."""
        assert allowed_file("document.pdf") is True
        assert allowed_file("notes.md") is True
        assert allowed_file("data.txt") is True
        assert allowed_file("readme.markdown") is True

    def test_case_insensitivity(self):
        """Test that extension checking is case-insensitive."""
        assert allowed_file("document.PDF") is True
        assert allowed_file("notes.Md") is True
        assert allowed_file("DATA.TXT") is True

    def test_multiple_dots(self):
        """Test files with multiple dots in the name."""
        assert allowed_file("my.document.v1.pdf") is True
        assert allowed_file("archive.tar.gz") is False

    def test_invalid_extensions(self):
        """Test invalid file extensions."""
        assert allowed_file("image.jpg") is False
        assert allowed_file("script.py") is False
        assert allowed_file("executable.exe") is False

    def test_no_extension(self):
        """Test files with no extension."""
        assert allowed_file("README") is False
        assert allowed_file("makefile") is False

    def test_empty_and_none(self):
        """Test empty filename and None."""
        assert allowed_file("") is False
        assert allowed_file(None) is False

    def test_edge_cases(self):
        """Test edge cases like hidden files and trailing dots."""
        # Hidden file without extension: splitext returns ('.hiddenfile', '')
        assert allowed_file(".hiddenfile") is False
        # Hidden file with extension: splitext returns ('.hiddenfile', '.txt')
        # Actually splitext('.hiddenfile.txt') -> ('.hiddenfile', '.txt')
        assert allowed_file(".hiddenfile.txt") is True
        # Trailing dot: splitext returns ('file', '.')
        assert allowed_file("file.") is False

    def test_full_path(self):
        """Test files with full path."""
        assert allowed_file("/tmp/some/dir/document.pdf") is True
        assert allowed_file("/tmp/some/dir/document.exe") is False
