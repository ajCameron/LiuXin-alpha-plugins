"""
Standardize creator names, fingerprint titles and build file names.

The three classes carry LiuXin's older naming rules. The rules themselves live here,
while the word lists, character lists and text functions are class attributes that the
host fills in. With the empty defaults, nothing counts as a little word, a title or a
forbidden character.
"""

from __future__ import annotations

__stability__ = "experimental"
import itertools
import re
import uuid
from copy import deepcopy
from typing import Any, ClassVar, cast

from LiuXin_alpha_plugins.api.application import PluginHostUnavailable
from LiuXin_alpha_plugins.application import _translate as _

six_unicode = str
basestring = str


class _NullLog:
    """
    Accept log messages and discard them, until a host supplies a real log.
    """

    def log_variables(self, *args: Any) -> None:
        """
        Discard a message.


        :param args: Ignored.
        :return: None.
        """
        pass


def _missing_policy(*args: Any, **kwargs: Any) -> Any:
    """
    Stand in for a text function that the host has not supplied.


    :param args: Ignored.
    :param kwargs: Ignored.
    :return: Never returns.
    :raises PluginHostUnavailable: Always.
    """
    raise PluginHostUnavailable("The owning naming policy must supply normalization")


class TitleFingerprintBase:
    """
    Make text keys ("phashes") for finding books with the same title and authors.

    Spelling, spacing, word order and honorifics vary between sources, so two records of
    one book rarely match exactly. :meth:`make_phash` gives the single key stored with a
    title. :meth:`make_cand_phashes` gives the range of keys to try when searching. A
    match is only a hint: different books can share a key, and it says nothing about
    file contents.

    Example:
        >>> authors = ["Terry Pratchett", "Neil Gaiman"]
        >>> TitleFingerprintBase.make_phash("Good Omens", authors)
        'good_omens_gaiman_pratchett'


    :ivar little_words: Lower-case words to ignore, such as "the".
    :ivar drop_characters: Characters to remove, such as punctuation.
    :ivar drop_strings: Lower-case honorifics and suffixes to ignore in names.
    :ivar lower: Function that lower-cases text.
    :ivar input_error: Exception class for bad input. Not used by this class.
    :ivar log: Log for errors. Not used by this class.
    :ivar ascii_filename: Not used by this class.
    :ivar author_to_author_sort: Not used by this class.
    """

    little_words: ClassVar[set[str]] = set()
    drop_characters: ClassVar[set[str]] = set()
    drop_strings: ClassVar[set[str]] = set()
    lower = staticmethod(str.lower)
    input_error = ValueError
    log: Any = _NullLog()
    ascii_filename = staticmethod(_missing_policy)
    author_to_author_sort = staticmethod(_missing_policy)

    @classmethod
    def creator_standardize(cls, creator_string):
        """
        Standardize a creator's name with :class:`CreatorStandardizerBase`.


        :param creator_string: Name to standardize.
        :return: The name in ``First Last`` order.
        """
        return CreatorStandardizerBase.standardize_creator(creator_string)

    @classmethod
    def make_phash(cls, title, authors):
        """
        Make the key to store with a title.

        The key is the standardized title followed by the last word of each author's
        name, sorted alphabetically.


        :param title: Title of the book.
        :param authors: List of author names, one name per entry.
        :return: The key, with words joined by underscores.
        """
        authors_list = cls.__do_author_list_standardization(authors)
        title_string = cls.__do_title_standardization(title)
        title_string = title_string.strip()
        title_string = re.sub("\\s+", "_", title_string)
        author_last_names = sorted([a.split(" ")[-1] for a in authors_list])
        author_string = "_".join(author_last_names)
        return "{}_{}".format(title_string, author_string)

    @classmethod
    def make_cand_phashes(cls, title, authors):
        """
        Make every key worth trying when searching for a title.

        The set always includes the title alone. With up to three authors it adds each
        order of the authors, using any one word from each name. With four or more it
        adds each order of their surnames only.

        The number of orders grows factorially: eight authors give about 40,000 keys and
        ten give 3.6 million. A cheaper rule for long author lists exists in the code,
        but its test (``>= 4 < 6``) is always true, so the rule is never reached.

        Example:
            >>> keys = TitleFingerprintBase.make_cand_phashes("Dune", ["Frank Herbert"])
            >>> sorted(keys)
            ['dune', 'dune_frank', 'dune_herbert']


        :param title: Title of the book.
        :param authors: Author names; entries joined by ``&`` are split.
        :return: Set of keys.
        """
        authors_list = []
        for author in authors:
            if "&" in author:
                authors_list += author.split("&")
            else:
                authors_list += [author]
        authors_list = cls.__do_author_list_standardization(authors_list)
        title_string = cls.__do_title_standardization(title)
        phashes = set()
        if len(authors_list) < 4:
            phashes.add(title_string)
            author_phash_strings = cls.cand_author_strings(authors_list)
            for author_phash in author_phash_strings:
                phashes.add("{}_{}".format(title_string, author_phash))
            return phashes
        elif len(authors_list) >= 4 < 6:
            phashes.add(title_string)
            author_surnames = [a.split(" ")[-1] for a in authors_list]
            author_phash_strings = cls._get_all_orderings(
                author_surname_list=author_surnames
            )
            for author_phash in author_phash_strings:
                phashes.add("{}_{}".format(title_string, author_phash))
            return phashes
        else:
            phashes.add(title_string)
            author_surnames = sorted([a.split(" ")[-1] for a in authors_list])
            author_phash = "_".join(author_surnames)
            phashes.add("{}_{}".format(title_string, author_phash))
            return phashes

    @classmethod
    def __do_title_standardization(cls, title_string):
        """
        Lower-case a title, remove ignored words and characters, and join the rest.


        :param title_string: Title of the book.
        :return: The title, with words joined by underscores.
        """
        title_string = cls.lower(title_string)
        title_string = cls.normalize_whitespace(title_string)
        title_string = cls.scrub_little_words(title_string)
        title_string = cls.scrub_forbidden_character(title_string)
        title_string = re.sub("\\s+", "_", title_string)
        return title_string

    @classmethod
    def __do_author_list_standardization(cls, authors_list):
        """
        Put each author's name in the form used for keys.

        Names become lower case in ``first last`` order, without honorifics, ignored
        words or ignored characters.


        :param authors_list: Author names.
        :return: New list of names in the same order.
        """
        authors_list = [cls.lower(a) for a in authors_list]
        authors_list = [cls.swap_first_last(a) for a in authors_list]
        authors_list = [cls.normalize_whitespace(a) for a in authors_list]
        authors_list = [cls.drop_prefixes_suffixes(a) for a in authors_list]
        authors_list = [cls.scrub_little_words(a) for a in authors_list]
        authors_list = [cls.scrub_forbidden_character(a) for a in authors_list]
        return authors_list

    @classmethod
    def swap_first_last(cls, author_string):
        """
        Turn ``Last, First`` into ``First Last``.

        Text without exactly one comma is only trimmed.

        Example:
            >>> TitleFingerprintBase.swap_first_last("Le Guin, Ursula")
            'Ursula Le Guin'


        :param author_string: Name to reorder.
        :return: The reordered name.
        """
        if "," in author_string:
            author_tokens = author_string.split(",")
            if len(author_tokens) == 2:
                return author_tokens[1].strip() + " " + author_tokens[0].strip()
        return author_string.strip()

    @classmethod
    def normalize_whitespace(cls, author_string):
        """
        Replace each run of whitespace with a single space.


        :param author_string: Text to tidy; titles are accepted as well as names.
        :return: The tidied text. A leading or trailing space may remain.
        """
        return re.sub("\\s+", " ", author_string)

    @classmethod
    def drop_prefixes_suffixes(cls, author_string):
        """
        Remove honorifics and suffixes, such as "Dr" or "Jr", from a name.

        Whole words are compared with ``drop_strings``, so "Jr." with its full stop is
        not matched by "jr".


        :param author_string: Name, with single spaces between words.
        :return: The remaining words.
        """
        authors_string_tokens = author_string.split(" ")
        filtered_tokens = []
        for token in authors_string_tokens:
            if cls.lower(token) in cls.drop_strings:
                pass
            else:
                filtered_tokens.append(token)
        return " ".join(filtered_tokens).strip()

    @classmethod
    def scrub_little_words(cls, string):
        """
        Remove the words listed in ``little_words``.


        :param string: Text, with single spaces between words.
        :return: The remaining words.
        """
        string_tokens = string.split(" ")
        filtered_tokens = []
        for token in string_tokens:
            if cls.lower(token) not in cls.little_words:
                filtered_tokens.append(token)
        return " ".join(filtered_tokens)

    @classmethod
    def scrub_forbidden_character(cls, string):
        """
        Remove the characters listed in ``drop_characters``.

        They are deleted, not replaced by a space, so "Catch-22" becomes "Catch22".


        :param string: Text to clean.
        :return: The remaining characters.
        """
        allowed_chars = []
        for char in string:
            if char not in cls.drop_characters:
                allowed_chars.append(char)
        return "".join(allowed_chars)

    @classmethod
    def cand_author_strings(cls, author_name_list):
        """
        Combine names in every order, taking one word from each name.


        :param author_name_list: Standardized names.
        :return: Set of candidates, with words joined by underscores.
        """
        all_matches = set()
        for author_orders in itertools.permutations(author_name_list):
            all_matches = all_matches.union(cls._do_one_ordering(author_orders))
        return all_matches

    @classmethod
    def _get_all_orderings(cls, author_surname_list):
        """
        Join surnames in every possible order.

        The result grows factorially with the number of names.


        :param author_surname_list: Surnames.
        :return: Set of orderings, with names joined by underscores.
        """
        author_phashes = set()
        for ordering in itertools.permutations(author_surname_list):
            author_phashes.add("_".join(ordering))
        return author_phashes

    @classmethod
    def _do_one_ordering(cls, ordered_author_name_list):
        """
        Combine names in the order given, taking one word from each name.

        Example:
            >>> sorted(TitleFingerprintBase._do_one_ordering(["ann lee", "bo"]))
            ['ann_bo', 'lee_bo']


        :param ordered_author_name_list: Standardized names.
        :return: Set of candidates, with words joined by underscores.
        """
        match_strings = {""}
        for author_name in ordered_author_name_list:
            new_match_strings = set()
            for author_token in author_name.split(" "):
                for partial_string in deepcopy(match_strings):
                    if partial_string:
                        new_match_strings.add(partial_string + "_" + author_token)
                    else:
                        new_match_strings.add(author_token)
            match_strings = new_match_strings
        return match_strings


class CreatorStandardizerBase:
    """
    Rewrite creators' names in one consistent style.


    :ivar input_error: Exception class for a name that cannot be processed.
    :ivar log: Log for errors.
    :ivar little_words: Not used by this class.
    :ivar drop_characters: Not used by this class.
    :ivar drop_strings: Not used by this class.
    :ivar lower: Not used by this class.
    :ivar ascii_filename: Not used by this class.
    :ivar author_to_author_sort: Not used by this class.
    """

    little_words: ClassVar[set[str]] = set()
    drop_characters: ClassVar[set[str]] = set()
    drop_strings: ClassVar[set[str]] = set()
    lower = staticmethod(str.lower)
    input_error = ValueError
    log: Any = _NullLog()
    ascii_filename = staticmethod(_missing_policy)
    author_to_author_sort = staticmethod(_missing_policy)

    @classmethod
    def standardize_creator(cls, creator_string):
        """
        Rewrite a name as ``First Last``, with spaced initials and capitals.

        One comma is taken to mean ``Last, First``. Runs of capitals become initials,
        single letters get a full stop, and "Mc" and "Mac" are joined to the capital
        that follows.

        .. warning::

            This is only safe for names made of ASCII letters, digits, spaces and full
            stops. When a name starts with an ASCII letter, everything from the first
            other character onwards is **lost**: ``"Flann O'Brien"`` becomes ``"Flann
            O."`` and ``"Gabriel García Márquez"`` becomes ``"Gabriel Garc"``. Do not
            store the result as the only copy of a name.

        Example:
            >>> CreatorStandardizerBase.standardize_creator("tolkien, JRR")
            'J. R. R. Tolkien'


        :param creator_string: Name to rewrite.
        :return: The rewritten name; an empty string stays empty.
        """
        creator_string = deepcopy(creator_string)
        input_string_tokenized = creator_string.split(",")
        if len(input_string_tokenized) == 1:
            working_string = input_string_tokenized[0]
        elif len(input_string_tokenized) == 2:
            working_string = input_string_tokenized[1] + " " + input_string_tokenized[0]
        elif len(input_string_tokenized) > 2:
            working_string = ",".join(input_string_tokenized)
        else:
            err_str = "standardize_name has failed. Input could not be parsed."
            cls.log.log_variables(err_str, "ERROR", ("creator_string", creator_string))
            raise cls.input_error(err_str)
        working_string = re.sub("\\s+", " ", working_string)
        double_caps_re = "[a-zA-Z0-9. ]*[A-Z][A-Z][a-zA-Z0-9. ]*"
        double_caps_pat = re.compile(double_caps_re)
        while double_caps_pat.match(working_string) is not None:
            working_string = re.sub(
                "(?P<I>[A-Z])(?P<II>[A-Z])", "\\g<I>. \\g<II>", working_string
            )
        working_string = re.sub(
            "(?P<I>\\.)(?P<II>[^\\.\\s])", "\\g<I> \\g<II>", working_string
        )
        isolated_lower_re = "([a-zA-Z0-9.\\s]*\\s)([a-z])(\\s[a-zA-Z0-9.\\s]*)"
        isolated_lower_pat = re.compile(isolated_lower_re)
        while (match := isolated_lower_pat.match(working_string)) is not None:
            working_string = match.group(1) + match.group(2).upper() + match.group(3)
        isolated_capital_regex = "([a-zA-Z0-9. ]*\\s)([A-Z])\\s([a-zA-Z0-9. ]*)"
        isolated_capital_pat = re.compile(isolated_capital_regex)
        while (match := isolated_capital_pat.match(working_string)) is not None:
            working_string = (
                match.group(1) + match.group(2).upper() + ". " + match.group(3)
            )
        first_letter_regex = "([a-zA-Z])([a-zA-Z0-9.\\s]*)"
        first_letter_pat = re.compile(first_letter_regex)
        working_string_match = first_letter_pat.match(working_string)
        if working_string_match is not None:
            working_string = working_string_match.group(
                1
            ).upper() + working_string_match.group(2)
        pre_capital_insert_regex = "([a-zA-Z0-9.\\s]*[a-z])([A-Z])([a-zA-Z0-9.\\s]*)"
        pre_capital_insert_pat = re.compile(pre_capital_insert_regex)
        while (match := pre_capital_insert_pat.match(working_string)) is not None:
            working_string = match.group(1) + " " + match.group(2) + match.group(3)
        working_string_tokens = working_string.split()
        new_tokens = []
        for token in working_string_tokens:
            if len(token) == 0:
                current_token = ""
            elif len(token) == 1:
                current_token = token[0].upper() + "."
            else:
                current_token = token[0].upper() + token[1:]
            new_tokens.append(current_token)
        working_string = " ".join(new_tokens)
        post_mc_space_regex = "([a-zA-Z0-9.\\s]*)(Mc|Mac) ([A-Z][a-zA-Z0-9.\\s]*)"
        post_mc_space_pat = re.compile(post_mc_space_regex)
        while (match := post_mc_space_pat.match(working_string)) is not None:
            working_string = match.group(1) + match.group(2) + match.group(3)
        working_string = re.sub("\\s+", " ", working_string).strip()
        return working_string


class NameGeneratorBase:
    """
    Build names for the files and folders in a folder-based Store.

    Names describe the book for people browsing the folder, and carry database IDs so
    that LiuXin can recognize the file. They are only suggestions: nothing here checks
    that a name is free or reserves it.


    :ivar recognized_restrictions: The restrictions that can be given, with a
        description of each.
    :ivar template_list: File-name patterns, most detailed first. Later ones are tried
        when a name is too long.
    :ivar book_file_template_list: Patterns for book covers.
    :ivar creator_file_template_list: Patterns for creator images.
    :ivar series_file_template_list: Patterns for series images.
    :ivar bad_character_map: Characters that are unsafe in file names, with their
        replacements.
    :ivar ascii_filename: Function that makes text safe for a file name. The host must
        supply it.
    :ivar author_to_author_sort: Function that turns a name into its sort form. The host
        must supply it.
    :ivar input_error: Exception class for bad input.
    :ivar log: Log for errors.
    :ivar little_words: Not used by this class.
    :ivar drop_characters: Not used by this class.
    :ivar drop_strings: Not used by this class.
    :ivar lower: Not used by this class.
    """

    little_words: ClassVar[set[str]] = set()
    drop_characters: ClassVar[set[str]] = set()
    drop_strings: ClassVar[set[str]] = set()
    lower = staticmethod(str.lower)
    input_error = ValueError
    log: Any = _NullLog()
    ascii_filename = staticmethod(_missing_policy)
    author_to_author_sort = staticmethod(_missing_policy)
    recognized_restrictions = {
        "total_name_length": "The total length of the name of the file - including extension. Must be an integer",
        "extlen": "The maximum length of the extensions for a file - must be an integer",
    }
    template_list = [
        "{0[title]} by {0[creators]}{0[series]}{0[book]}{0[folder]}{0[file]}{0[file_priority]}{0[tag]}.{0[extension]}",
        "{0[title]} by {0[creators_short]}{0[series]}{0[book]}{0[folder]}{0[file]}{0[file_priority]}{0[tag]}.{0[extension]}",
        "{0[title]} by {0[creators]}{0[series]}{0[folder]}{0[file]}{0[file_priority]}{0[tag]}.{0[extension]}",
        "{0[title]} by {0[creators_short]}{0[series]}{0[folder]}{0[file]}{0[file_priority]}{0[tag]}.{0[extension]}",
        "{0[title]} by {0[creators]}{0[series]}{0[file]}{0[file_priority]}{0[tag]}.{0[extension]}",
        "{0[title]} by {0[creators_short]}{0[series]}{0[file]}{0[file_priority]}{0[tag]}.{0[extension]}",
        "{0[title]} by {0[creators]}{0[series]}{0[file_priority]}{0[tag]}.{0[extension]}",
        "{0[title]} by {0[creators_short]}{0[series]}{0[file_priority]}{0[tag]}.{0[extension]}",
        "{0[title]} by {0[creators]}{0[series]}{0[tag]}.{0[extension]}",
        "{0[title]} by {0[creators_short]}{0[series]}{0[tag]}.{0[extension]}",
    ]
    book_file_template_list = [
        "{0[title]} by {0[creator_sort]} - cover_id {0[cover_id]}.{0[extension]}"
    ]
    creator_file_template_list = [
        "{0[creator]} - cover_id {0[cover_id]}.{0[extension]}"
    ]
    series_file_template_list = ["{0[series]} - cover_id {0[cover_id]}.{0[extension]}"]
    bad_character_map = {
        "~": "-",
        "#": "-",
        "%": "-",
        "&": " and ",
        "*": "-",
        "{": "(",
        "}": ")",
        "\\": "-",
        ":": "-",
        ";": "-",
        "<": "(",
        ">": ")",
        "?": "-",
        "/": "-",
        "+": "-",
        "|": "-",
        '"': "-",
        ",": "-",
        ".": "-",
    }

    def __init__(self, restrictions=None):
        """
        Create a generator, optionally limiting the names it makes.


        :param restrictions: Limits by name, from ``recognized_restrictions``, or None
            for no limits. Unknown names are ignored.
        :return: None.
        """
        if restrictions is not None:
            self.restrictions = restrictions
        else:
            self.restrictions = dict()

    def __sanitize_name_str(self, name_str):
        """
        Replace characters that are unsafe in a file name, full stops included.


        :param name_str: Text to clean.
        :return: The cleaned text.
        """
        name_str = six_unicode(name_str)
        for bad_char in self.bad_character_map:
            bad_char_rep = self.bad_character_map[bad_char]
            name_str = name_str.replace(bad_char, bad_char_rep)
        return name_str

    def __sanitize_ext_str(self, ext_str):
        """
        Replace unsafe characters but keep full stops.


        :param ext_str: Extension, or a whole file name with one.
        :return: The cleaned text.
        """
        ext_str = six_unicode(ext_str)
        for bad_char in self.bad_character_map:
            if bad_char == ".":
                continue
            bad_char_rep = self.bad_character_map[bad_char]
            ext_str = ext_str.replace(bad_char, bad_char_rep)
        return ext_str

    def make_file_name(
        self,
        title,
        creator_rows,
        extension,
        series=None,
        series_index=None,
        book_id=None,
        folder_id=None,
        file_id=None,
        file_priority=None,
        tag=None,
        forbidden_names=None,
    ):
        """
        Make a file name from a book's details and database IDs.

        The patterns in ``template_list`` are tried in turn, leaving out more detail
        each time, until a name meets the restrictions.

        .. warning::

            This method has not been fully converted from Python 2. It decodes the
            results of ``ascii_filename`` as bytes, but creator names must also be
            bytes, so ordinary text raises :class:`AttributeError`. The creators also
            appear as "Unknown" unless at least one of them has a short name.


        :param title: Title of the book.
        :param creator_rows: Rows for the creators, each with ``creator`` and
            ``creator_short_name``.
        :param extension: Extension for the file. Any full stops are removed.
        :param series: Name of the series, or None.
        :param series_index: Position in the series.
        :param book_id: Database ID of the book, or None to leave it out.
        :param folder_id: Database ID of the folder, or None to leave it out.
        :param file_id: Database ID of the file, or None to leave it out.
        :param file_priority: Priority of the file, or None to leave it out.
        :param tag: Extra text to add before the extension.
        :param forbidden_names: Accepted but ignored: the result may be one of these
            names.
        :return: A file name.
        :raises NotImplementedError: If no pattern gives a short enough name.
        """
        if self.restrictions is not None:
            if (
                self.restrictions.get("extlen", None) is not None
                and extension is not None
            ):
                if self.restrictions["extlen"] < len(extension):
                    err_str = (
                        "make_file_name was passed an extension which was too long"
                    )
                    self.log.log_variables(
                        err_str,
                        "ERROR",
                        ("extension", extension),
                        ("self.restrictions", self.restrictions),
                    )
                    raise self.input_error(err_str)
        fn_components = dict()
        fn_components["title"] = (
            self.ascii_filename(title.lstrip()).decode("ascii", "replace").rstrip()
        )
        if len(creator_rows) == 0:
            fn_components["creators"] = ""
        else:
            creator_strings = []
            creator_short_strings = []
            for creator_row in creator_rows:
                creator_name = self.__sanitize_name_str(
                    self.ascii_filename(
                        creator_row["creator"].lstrip().decode("ascii", "replace")
                    ).rstrip()
                )
                creator_strings.append(creator_name)
                cr_short_name = creator_row["creator_short_name"]
                if isinstance(cr_short_name, basestring):
                    creator_short_name = self.__sanitize_name_str(
                        self.ascii_filename(cr_short_name.lstrip())
                        .decode("ascii", "replace")
                        .rstrip()
                    )
                    creator_short_strings.append(creator_short_name)
            if len(creator_short_strings) > 0:
                fn_components["creators"] = " & ".join(creator_strings)
            else:
                fn_components["creators"] = _("Unknown")
            if len(creator_short_strings) > 0:
                fn_components["creators_short"] = "&".join(creator_short_strings)
            else:
                fn_components["creators_short"] = _("Unknown")
        extension = cast(str, extension).replace(".", "")
        fn_components["extension"] = self.__sanitize_name_str(
            self.ascii_filename(six_unicode(extension).lstrip())
            .decode("ascii", "replace")
            .rstrip()
        )
        if series and six_unicode(series).lower() != "none":
            series_name_str = self.__sanitize_name_str(
                self.ascii_filename(series.lstrip()).decode("ascii", "replace").rstrip()
            )
            series_pos_str = self.__sanitize_name_str(
                self.ascii_filename(six_unicode(series_index).lstrip())
                .decode("ascii", "replace")
                .rstrip()
            )
            fn_components["series"] = " - {0} # {1}".format(
                series_name_str, series_pos_str
            )
        else:
            fn_components["series"] = ""
        if book_id:
            book_id_str = self.__sanitize_name_str(
                self.ascii_filename(six_unicode(book_id).lstrip())
                .decode("ascii", "replace")
                .rstrip()
            )
            fn_components["book"] = " - lx_book_id # {}".format(book_id_str)
        else:
            fn_components["book"] = ""
        if folder_id:
            folder_id_str = self.__sanitize_name_str(
                self.ascii_filename(six_unicode(folder_id).lstrip())
                .decode("ascii", "replace")
                .rstrip()
            )
            fn_components["folder"] = " - lx_folder # {}".format(folder_id_str)
        else:
            fn_components["folder"] = ""
        if file_id:
            file_id_str = self.__sanitize_name_str(
                self.ascii_filename(six_unicode(file_id).lstrip())
                .decode("ascii", "replace")
                .rstrip()
            )
            fn_components["file"] = " - lx_file # {}".format(file_id_str)
        else:
            fn_components["file"] = ""
        if file_priority:
            file_priority_str = self.__sanitize_name_str(
                self.ascii_filename(six_unicode(file_priority).lstrip())
                .decode("ascii", "replace")
                .rstrip()
            )
            fn_components["file_priority"] = " - file_priority # {}".format(
                file_priority_str
            )
        else:
            fn_components["file_priority"] = ""
        if tag:
            tag_str = self.__sanitize_name_str(
                self.ascii_filename(six_unicode(tag).lstrip())
                .decode("ascii", "replace")
                .rstrip()
            )
            fn_components["tag"] = tag_str
        else:
            fn_components["tag"] = ""
        for template in self.template_list:
            file_name_str = template.format(fn_components)
            if self.check_against_restrictions(file_name_str):
                return file_name_str
        raise NotImplementedError(
            "Couldn't make_file_name under the current restrictions"
        )

    def make_file_name_meta(
        self,
        meta_row,
        extension,
        folder_id=None,
        file_id=None,
        file_priority=None,
        tag=None,
    ):
        """
        Make a file name from a row of the ``meta`` view.

        This works like :meth:`make_file_name`, always includes the book's ID, and has
        the same unfinished conversion from Python 2: ``ascii_filename`` must return
        bytes, and the authors then appear in the form ``b'...'``. Only patterns that
        use the full list of creators can be filled in, so :class:`KeyError` is raised
        if the most detailed name is too long.


        :param meta_row: Row with ``id``, ``title``, ``authors``, ``series`` and
            ``series_index``.
        :param extension: Extension for the file. Any full stops are removed.
        :param folder_id: Database ID of the folder, or None to leave it out.
        :param file_id: Database ID of the file, or None to leave it out.
        :param file_priority: Priority of the file, or None to leave it out.
        :param tag: Extra text to add before the extension.
        :return: A file name.
        """
        if self.restrictions is not None:
            if (
                self.restrictions.get("extlen", None) is not None
                and extension is not None
            ):
                if self.restrictions["extlen"] < len(extension):
                    err_str = (
                        "make_file_name was passed an extension which was too long"
                    )
                    self.log.log_variables(
                        err_str,
                        "ERROR",
                        ("extension", extension),
                        ("self.restrictions", self.restrictions),
                    )
                    raise self.input_error(err_str)
        fn_components = dict()
        fn_components["title"] = self.__sanitize_name_str(
            self.ascii_filename(meta_row["title"].lstrip())
            .decode("ascii", "replace")
            .rstrip()
        )
        if not meta_row["authors"]:
            fn_components["creators"] = ""
        else:
            fn_components["creators"] = self.__sanitize_name_str(
                self.ascii_filename(meta_row["authors"])
            )
        extension = cast(str, extension).replace(".", "")
        fn_components["extension"] = self.__sanitize_name_str(
            self.ascii_filename(six_unicode(extension).lstrip())
            .decode("ascii", "replace")
            .rstrip()
        )
        if meta_row["series"] and six_unicode(meta_row["series"]).lower() != "none":
            series = meta_row["series"]
            series_name_str = self.__sanitize_name_str(
                self.ascii_filename(series.lstrip()).decode("ascii", "replace").rstrip()
            )
            series_pos_str = self.__sanitize_name_str(
                self.ascii_filename(six_unicode(meta_row["series_index"]).lstrip())
                .decode("ascii", "replace")
                .rstrip()
            )
            fn_components["series"] = " - {0} # {1}".format(
                series_name_str, series_pos_str
            )
        else:
            fn_components["series"] = ""
        book_id_str = self.__sanitize_name_str(
            self.ascii_filename(six_unicode(meta_row["id"]).lstrip())
            .decode("ascii", "replace")
            .rstrip()
        )
        fn_components["book"] = " - lx_book_id # {}".format(book_id_str)
        if folder_id:
            folder_id_str = self.__sanitize_name_str(
                self.ascii_filename(six_unicode(folder_id).lstrip())
                .decode("ascii", "replace")
                .rstrip()
            )
            fn_components["folder"] = " - lx_folder # {}".format(folder_id_str)
        else:
            fn_components["folder"] = ""
        if file_id:
            file_id_str = self.__sanitize_name_str(
                self.ascii_filename(six_unicode(file_id).lstrip())
                .decode("ascii", "replace")
                .rstrip()
            )
            fn_components["file"] = " - lx_file # {}".format(file_id_str)
        else:
            fn_components["file"] = ""
        if file_priority:
            file_priority_str = self.__sanitize_name_str(
                self.ascii_filename(six_unicode(file_priority).lstrip())
                .decode("ascii", "replace")
                .rstrip()
            )
            fn_components["file_priority"] = " - file_priority # {}".format(
                file_priority_str
            )
        else:
            fn_components["file_priority"] = ""
        if tag:
            tag_str = self.__sanitize_name_str(
                self.ascii_filename(six_unicode(tag).lstrip())
                .decode("ascii", "replace")
                .rstrip()
            )
            fn_components["tag"] = tag_str
        else:
            fn_components["tag"] = ""
        for template in self.template_list:
            file_name_str = template.format(fn_components)
            if self.check_against_restrictions(file_name_str):
                return file_name_str
        raise NotImplementedError(
            "Couldn't make_file_name under the current restrictions"
        )

    def make_book_folder_name_from_row(self, title_row):
        """
        Make a folder name from a title row, using only the title.


        :param title_row: Row with ``title``.
        :return: A folder name. It has no ID, so books with the same title get the same
            name.
        """
        return self.__sanitize_name_str(
            self.ascii_filename(six_unicode(title_row["title"]))
        )

    def make_book_folder_name(self, meta_row, folder_id):
        """
        Make a folder name for a book, in a readable part and an identifying part.

        The caller joins the two, and can shorten the readable part without losing the
        identity. The second part ends in five random characters, so each call gives a
        different name.


        :param meta_row: Row with ``id``, ``title`` and ``series_index``.
        :param folder_id: Database ID of the folder.
        :return: The readable name, then a tag holding the folder and book IDs.
        """
        title_string = self.__sanitize_name_str(
            self.ascii_filename(six_unicode(meta_row["title"]))
        )
        if title_string.lower() == "none":
            title_string = None
        if title_string is not None:
            book_name = self.__sanitize_name_str(
                self.ascii_filename(six_unicode(title_string))
            )
        else:
            book_name = _("Unknown")
        series_index = self.__sanitize_name_str(
            self.ascii_filename(six_unicode(meta_row["series_index"]))
        )
        if series_index.lower() == "none":
            series_index = None
        if series_index is not None:
            book_name = six_unicode(series_index) + " - " + book_name
        book_tag = " - LX_{}_(2_{})_{}".format(
            folder_id, meta_row["id"], str(uuid.uuid4())[:5]
        )
        return (book_name, book_tag)

    def make_series_folder_name(self, series_row):
        """
        Make a folder name for a series.


        :param series_row: Row with ``series`` and ``series_id``.
        :return: The series name, or a placeholder with its ID if it has no name.
        """
        if series_row["series"] is None:
            return "Placeholder - series {}".format(series_row["series_id"])
        return self.__sanitize_name_str(six_unicode(series_row["series"]))

    def make_creators_folder_name(self, creator_list, folder_id):
        """
        Make a folder name for a group of creators, in readable and identifying parts.

        This can write to the database: a creator without a sort name is given one, and
        its row is saved. The identifying part ends in five random characters, so each
        call gives a different name.


        :param creator_list: Creator rows, most important first, each with ``creator``,
            ``creator_id`` and ``creator_sort``.
        :param folder_id: Database ID of the folder.
        :return: The sort names joined by ``&``, then a tag holding the folder and
            creator IDs.
        :raises Exception: ``input_error``, if the list is empty.
        """
        if len(creator_list) == 0:
            err_str = "make_creators_folder_name has been passed a blank index.\n"
            raise self.input_error(err_str)
        creator_sort_list = []
        for creator in creator_list:
            if creator["creator_sort"] == "None" or creator["creator_sort"] is None:
                creator["creator_sort"] = self.__sanitize_name_str(
                    self.ascii_filename(self.author_to_author_sort(creator["creator"]))
                )
                creator.sync()
                creator_sort_list.append(creator["creator_sort"])
            else:
                creator_sort_list.append(creator["creator_sort"])
        creator_id_list = [
            "4_{}".format(creator["creator_id"]) for creator in creator_list
        ]
        creator_sort_str = " & ".join(creator_sort_list)
        creator_ids_str = "-".join(creator_id_list)
        folder_tag = (
            " - LX_{}_(".format(folder_id)
            + creator_ids_str
            + ")_{}".format(str(uuid.uuid4())[:5])
        )
        return (creator_sort_str, folder_tag)

    def check_against_restrictions(self, candidate_string):
        """
        Return whether a name is short enough.

        Only ``total_name_length`` is checked here. ``extlen`` is applied while a name
        is being built.


        :param candidate_string: Name to check.
        :return: True if the name is within the limit or there is none.
        """
        if self.restrictions is None:
            return True
        total_name_length = self.restrictions.get("total_name_length", None)
        if total_name_length is not None and len(candidate_string) > total_name_length:
            return False
        else:
            return True

    def update_file_name_folder(self, file_name, old_folder_id, new_folder_id):
        """
        Replace the folder ID inside a file name when the file moves.

        Example:
            >>> names = NameGeneratorBase()
            >>> names.update_file_name_folder("Dune - lx_folder # 12.epub", 12, 40)
            'Dune - lx_folder # 40.epub'


        :param file_name: Current file name.
        :param old_folder_id: Accepted but ignored: whatever folder ID is present is
            replaced.
        :param new_folder_id: ID to write in its place.
        :return: The new name, or the same name if it holds no folder ID.
        """
        new_folder_id = self.__sanitize_name_str(six_unicode(new_folder_id))
        folder_id_re = " - lx_folder # ([0-9]+)"
        folder_new_id_string = " - lx_folder # {}".format(new_folder_id)
        return re.sub(pattern=folder_id_re, repl=folder_new_id_string, string=file_name)

    def make_book_cover_name(self, book_row, cover_id, extension):
        """
        Make a file name for a book's cover, reading the book's details from its
        database.


        :param book_row: Database row for the book, with ``book_id``.
        :param cover_id: Database ID of the cover.
        :param extension: Extension of the image, with or without a dot.
        :return: A file name.
        :raises NotImplementedError: If the name is too long.
        """
        book_meta_row = book_row.db.driver_wrapper.get_view_row_from_id(
            "meta", book_row["book_id"]
        )
        return self.make_book_cover_name_meta(book_meta_row, cover_id, extension)

    def make_book_cover_name_meta(self, book_meta_row, cover_id, extension):
        """
        Make a file name for a book's cover from a row of the ``meta`` view.


        :param book_meta_row: Row with ``title`` and ``authors``.
        :param cover_id: Database ID of the cover.
        :param extension: Extension of the image, with or without a dot.
        :return: A file name.
        :raises NotImplementedError: If the name is too long.
        """
        bcn_components = dict()
        bcn_components["title"] = self.__sanitize_name_str(book_meta_row["title"])
        bcn_components["creator_sort"] = self.__sanitize_name_str(
            book_meta_row["authors"]
        )
        if not extension.startswith("."):
            bcn_components["extension"] = self.__sanitize_name_str(extension)
        else:
            bcn_components["extension"] = self.__sanitize_name_str(extension[1:])
        bcn_components["cover_id"] = self.__sanitize_name_str(six_unicode(cover_id))
        for template in self.book_file_template_list:
            book_cover_name = template.format(bcn_components)
            if self.check_against_restrictions(book_cover_name):
                return book_cover_name
        raise NotImplementedError(
            "Couldn't make_book_cover_name under the current restrictions"
        )

    def make_series_image_name(self, series_row, cover_id, extension):
        """
        Make a file name for a series image.


        :param series_row: Row with ``series``.
        :param cover_id: Database ID of the image.
        :param extension: Extension of the image, with or without a dot.
        :return: A file name.
        :raises NotImplementedError: If the name is too long.
        """
        scn_components = dict()
        scn_components["series"] = self.__sanitize_name_str(series_row["series"])
        if extension.startswith("."):
            scn_components["extension"] = self.__sanitize_name_str(extension[1:])
        else:
            scn_components["extension"] = self.__sanitize_name_str(extension)
        scn_components["cover_id"] = self.__sanitize_name_str(six_unicode(cover_id))
        for template in self.series_file_template_list:
            series_image_name = template.format(scn_components)
            if self.check_against_restrictions(series_image_name):
                return series_image_name
        raise NotImplementedError(
            "Couldn't make_series_image_name under the current restrictions"
        )

    def make_creator_image_name(self, creator_row, cover_id, extension):
        """
        Make a file name for a picture of a creator.


        :param creator_row: Row with ``creator``.
        :param cover_id: Database ID of the image.
        :param extension: Extension of the image, with or without a dot.
        :return: A file name.
        :raises NotImplementedError: If the name is too long.
        """
        cn_components = dict()
        cn_components["creator"] = self.__sanitize_name_str(creator_row["creator"])
        if extension.startswith("."):
            cn_components["extension"] = self.__sanitize_name_str(extension[1:])
        else:
            cn_components["extension"] = self.__sanitize_name_str(extension)
        cn_components["cover_id"] = self.__sanitize_name_str(cover_id)
        for template in self.creator_file_template_list:
            creator_image_name = template.format(cn_components)
            if self.check_against_restrictions(creator_image_name):
                return creator_image_name
        raise NotImplementedError(
            "Couldn't make_creator_image_name under the current restrictions"
        )

    def make_generic_image_name(self, cover_row):
        """
        Make a file name for an image that has no name of its own.


        :param cover_row: Row with ``cover_id``, ``cover_extension`` and an empty
            ``cover_name``.
        :return: A file name.
        :raises NotImplementedError: If the image already has a name, or the new name is
            too long.
        """
        if cover_row["cover_name"] is not None:
            raise NotImplementedError(
                "cover_name is not None - cover_name {}".format(cover_row["cover_name"])
            )
        cover_row_id = self.__sanitize_name_str(cover_row["cover_id"])
        cover_row_ext = self.__sanitize_ext_str(cover_row["cover_extension"])
        if cover_row_ext.startswith("."):
            cover_row_ext = cover_row_ext[1:]
        cover_name = "generic cover - cover_id - {}.{}".format(
            cover_row_id, cover_row_ext
        )
        cover_name = self.__sanitize_ext_str(cover_name)
        if self.check_against_restrictions(cover_name):
            return cover_name
        raise NotImplementedError(
            "Couldn't make_generic_image_name under the current restrictions"
        )
