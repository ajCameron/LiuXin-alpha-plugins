"""Reusable name and fingerprint algorithms with host-selected normalization policy."""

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
    def log_variables(self, *args: Any) -> None:
        pass


def _missing_policy(*args: Any, **kwargs: Any) -> Any:
    raise PluginHostUnavailable("The owning naming policy must supply normalization")


class TitleFingerprintBase:
    """
    When called with a md object, generates a title-author phash which can be used to search the titles table for matches. Used when adding a title to the library to generate the title_phash - also used when trying to see if there's a book corresponding to that metadata in the library. This class exists to generate a range of reasonable phashes from the titles and authors - one of which will hopefully match so that the title in question can be retrieved. Generating the phash, and generating the candidate phashes when searching for a title are similar operations (and having the code for both in the same place just makes sense). ALWAYS USE THE UI. DO NOT LOAD THIS CLASS DIRECTLY.

    Example:
        Exercise TitlePhashHandler through a consuming regression::

            python -m pytest -q tests/plugins/test_plugin_base.py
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
        Standardize a name with the selected creator-standardization provider.
        Obtain this handler through plugins.application.title_phash_handler()
        so its creator callback is bound before use.

        Example:
            Exercise TitlePhashHandler.creator standardize through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param creator_string: Value supplied for creator string under the utility contract.
        :return: The normalized value, metadata record, path, stream result or collection
            described above.
        """
        return CreatorStandardizerBase.standardize_creator(creator_string)

    @classmethod
    def make_phash(cls, title, authors):
        """
        Takes a title and a list of authors names and generates a phash from them.

        Example:
            Exercise TitlePhashHandler.make phash through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param title: Value supplied for title under the utility contract.
        :param authors: Value supplied for authors under the utility contract.
        :return: The normalized value, metadata record, path, stream result or collection
            described above.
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
        Takes the title and an authors iterable - tries to generate reasonable phashes from these.

        Example:
            Exercise TitlePhashHandler.make cand phashes through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param title: Value supplied for title under the utility contract.
        :param authors: Value supplied for authors under the utility contract.
        :return: The normalized value, metadata record, path, stream result or collection
            described above.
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
        Standardize the title string.

        Example:
            Exercise TitlePhashHandler.  do title standardization through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param title_string: Value supplied for title string under the utility contract.
        :return: The normalized value, metadata record, path, stream result or collection
            described above.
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
        Tries to bring the given list of authors names into normal form.

        Example:
            Exercise TitlePhashHandler.  do author list standardization through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param authors_list: Value supplied for authors list under the utility contract.
        :return: The normalized value, metadata record, path, stream result or collection
            described above.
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
        Swamps the first and the last name, if the string is broken with a comma.

        Example:
            Exercise TitlePhashHandler.swap first last through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param author_string: Value supplied for author string under the utility contract.
        :return: The normalized value, metadata record, path, stream result or collection
            described above.
        """
        if "," in author_string:
            author_tokens = author_string.split(",")
            if len(author_tokens) == 2:
                return author_tokens[1].strip() + " " + author_tokens[0].strip()
        return author_string.strip()

    @classmethod
    def normalize_whitespace(cls, author_string):
        """
        Uses a regex replace to normalize all the whitespace down to single spaces.

        Example:
            Exercise TitlePhashHandler.normalize whitespace through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param author_string: Value supplied for author string under the utility contract.
        :return: The normalized value, metadata record, path, stream result or collection
            described above.
        """
        return re.sub("\\s+", " ", author_string)

    @classmethod
    def drop_prefixes_suffixes(cls, author_string):
        """
        Remove prefixes and suffixes from the given author string.

        Example:
            Exercise TitlePhashHandler.drop prefixes suffixes through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param author_string: Value supplied for author string under the utility contract.
        :return: The normalized value, metadata record, path, stream result or collection
            described above.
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
        Remove little words from the given string.

        Example:
            Exercise TitlePhashHandler.scrub little words through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param string: Value supplied for string under the utility contract.
        :return: The normalized value, metadata record, path, stream result or collection
            described above.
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
        Remove every forbidden character from the given string - replacing it with whitespace.

        Example:
            Exercise TitlePhashHandler.scrub forbidden character through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param string: Value supplied for string under the utility contract.
        :return: The normalized value, metadata record, path, stream result or collection
            described above.
        """
        allowed_chars = []
        for char in string:
            if char not in cls.drop_characters:
                allowed_chars.append(char)
        return "".join(allowed_chars)

    @classmethod
    def cand_author_strings(cls, author_name_list):
        """
        Takes an author names list - returns a set of candidate strings.

        Example:
            Exercise TitlePhashHandler.cand author strings through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param author_name_list: Value supplied for author name list under the utility
            contract.
        :return: The normalized value, metadata record, path, stream result or collection
            described above.
        """
        all_matches = set()
        for author_orders in itertools.permutations(author_name_list):
            all_matches = all_matches.union(cls._do_one_ordering(author_orders))
        return all_matches

    @classmethod
    def _get_all_orderings(cls, author_surname_list):
        """
        Takes a list of strings - returns a set of them in all possible orders. The size of this return scales factorially. So it can become a problem - fast.

        Example:
            Exercise TitlePhashHandler. get all orderings through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param author_surname_list: Value supplied for author surname list under the utility
            contract.
        :return: The normalized value, metadata record, path, stream result or collection
            described above.
        """
        author_phashes = set()
        for ordering in itertools.permutations(author_surname_list):
            author_phashes.add("_".join(ordering))
        return author_phashes

    @classmethod
    def _do_one_ordering(cls, ordered_author_name_list):
        """
        Build all author strings for one ordering of author names.

        Example:
            Exercise TitlePhashHandler. do one ordering through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param ordered_author_name_list: Value supplied for ordered author name list under
            the utility contract.
        :return: The normalized value, metadata record, path, stream result or collection
            described above.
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
    Class which presents a single method - standardize_creator. Which does it's best to bring a name into a standard form.

    Example:
        Exercise CreatorStandardize through a consuming regression::

            python -m pytest -q tests/plugins/test_plugin_base.py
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
        Brings a name into a standard form.

        Example:
            Exercise CreatorStandardize.standardize creator through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param creator_string: Value supplied for creator string under the utility contract.
        :return: The normalized value, metadata record, path, stream result or collection
            described above.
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
    Makes name for Files stored in the FolderStore.

    Example:
        Exercise BaseNameGenerator through a consuming regression::

            python -m pytest -q tests/plugins/test_plugin_base.py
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
        Initialize the class

        Example:
            Exercise BaseNameGenerator.  init   through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param restrictions: Value supplied for restrictions under the utility contract.
        :return: None; validated state is stored on the receiving object.
        """
        if restrictions is not None:
            self.restrictions = restrictions
        else:
            self.restrictions = dict()

    def __sanitize_name_str(self, name_str):
        """
        Remove and replace any characters in the bad characters map.

        Example:
            Exercise BaseNameGenerator.  sanitize name str through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param name_str: Value supplied for name str under the utility contract.
        :return: The normalized value, metadata record, path, stream result or collection
            described above.
        """
        name_str = six_unicode(name_str)
        for bad_char in self.bad_character_map:
            bad_char_rep = self.bad_character_map[bad_char]
            name_str = name_str.replace(bad_char, bad_char_rep)
        return name_str

    def __sanitize_ext_str(self, ext_str):
        """
        Remove and replace any characters in the bad character map. "." are still allowed.

        Example:
            Exercise BaseNameGenerator.  sanitize ext str through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param ext_str: Value supplied for ext str under the utility contract.
        :return: The normalized value, metadata record, path, stream result or collection
            described above.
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
        Make a name for a file - options to include a lot of information are included - the provided information may or may not be included depending on the restrictions imposed by the file length.

        Example:
            Exercise BaseNameGenerator.make file name through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param title: Value supplied for title under the utility contract.
        :param creator_rows: Value supplied for creator rows under the utility contract.
        :param extension: Value supplied for extension under the utility contract.
        :param series: Value supplied for series under the utility contract.
        :param series_index: Value supplied for series index under the utility contract.
        :param book_id: Value supplied for book id under the utility contract.
        :param folder_id: Value supplied for folder id under the utility contract.
        :param file_id: Value supplied for file id under the utility contract.
        :param file_priority: Value supplied for file priority under the utility contract.
        :param tag: Value supplied for tag under the utility contract.
        :param forbidden_names: Value supplied for forbidden names under the utility
            contract.
        :return: The normalized value, metadata record, path, stream result or collection
            described above.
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
        Takes a meta row retrieve from the database - extracts all the information it needs to make a name for a file and returns the new file name.

        Example:
            Exercise BaseNameGenerator.make file name meta through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param meta_row: Value supplied for meta row under the utility contract.
        :param extension: Value supplied for extension under the utility contract.
        :param folder_id: Value supplied for folder id under the utility contract.
        :param file_id: Value supplied for file id under the utility contract.
        :param file_priority: Value supplied for file priority under the utility contract.
        :param tag: Value supplied for tag under the utility contract.
        :return: The normalized value, metadata record, path, stream result or collection
            described above.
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
        Make the name of a book folder from the books title row

        Example:
            Exercise BaseNameGenerator.make book folder name from row through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param title_row: Value supplied for title row under the utility contract.
        :return: The normalized value, metadata record, path, stream result or collection
            described above.
        """
        return self.__sanitize_name_str(
            self.ascii_filename(six_unicode(title_row["title"]))
        )

    def make_book_folder_name(self, meta_row, folder_id):
        """
        Replace with a call to meta at some point.

        Example:
            Exercise BaseNameGenerator.make book folder name through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param meta_row: Value supplied for meta row under the utility contract.
        :param folder_id: Value supplied for folder id under the utility contract.
        :return: The normalized value, metadata record, path, stream result or collection
            described above.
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
        Make a name for a folder linked to a series.

        Example:
            Exercise BaseNameGenerator.make series folder name through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param series_row: Value supplied for series row under the utility contract.
        :return: The normalized value, metadata record, path, stream result or collection
            described above.
        """
        if series_row["series"] is None:
            return "Placeholder - series {}".format(series_row["series_id"])
        return self.__sanitize_name_str(six_unicode(series_row["series"]))

    def make_creators_folder_name(self, creator_list, folder_id):
        """
        Takes a list of creator rows - creates a nice name for them which can be easily parsed by the system. Assumes the list is sorted in order of name priority - i.e. first name first.

        Example:
            Exercise BaseNameGenerator.make creators folder name through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param creator_list: Value supplied for creator list under the utility contract.
        :param folder_id: Value supplied for folder id under the utility contract.
        :return: The normalized value, metadata record, path, stream result or collection
            described above.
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
        Checks the string against all the restrictions - returns True if it passes and False otherwise.

        Example:
            Exercise BaseNameGenerator.check against restrictions through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param candidate_string: Value supplied for candidate string under the utility
            contract.
        :return: The normalized value, metadata record, path, stream result or collection
            described above.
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
        Files are occasionally moved between folders - as the name of the file can depend on the folder it's in (the file name containing the id of the folder) it's then necessary to update the name of the file as well. Currently uses a regular expression - remember that files have to be placed inside a folder and cannot be placed at the root of a folder store - so the ids in both cases shouldn't be None.

        Example:
            Exercise BaseNameGenerator.update file name folder through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param file_name: Value supplied for file name under the utility contract.
        :param old_folder_id: Value supplied for old folder id under the utility contract.
        :param new_folder_id: Value supplied for new folder id under the utility contract.
        :return: The normalized value, metadata record, path, stream result or collection
            described above.
        """
        new_folder_id = self.__sanitize_name_str(six_unicode(new_folder_id))
        folder_id_re = " - lx_folder # ([0-9]+)"
        folder_new_id_string = " - lx_folder # {}".format(new_folder_id)
        return re.sub(pattern=folder_id_re, repl=folder_new_id_string, string=file_name)

    def make_book_cover_name(self, book_row, cover_id, extension):
        """
        Make a name for a book cover.

        Example:
            Exercise BaseNameGenerator.make book cover name through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param book_row: Value supplied for book row under the utility contract.
        :param cover_id: Value supplied for cover id under the utility contract.
        :param extension: Value supplied for extension under the utility contract.
        :return: The normalized value, metadata record, path, stream result or collection
            described above.
        """
        book_meta_row = book_row.db.driver_wrapper.get_view_row_from_id(
            "meta", book_row["book_id"]
        )
        return self.make_book_cover_name_meta(book_meta_row, cover_id, extension)

    def make_book_cover_name_meta(self, book_meta_row, cover_id, extension):
        """
        Takes metadata about a book in the form of a row from the meta view - makes a new name for that cover.

        Example:
            Exercise BaseNameGenerator.make book cover name meta through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param book_meta_row: Value supplied for book meta row under the utility contract.
        :param cover_id: Value supplied for cover id under the utility contract.
        :param extension: Value supplied for extension under the utility contract.
        :return: The normalized value, metadata record, path, stream result or collection
            described above.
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
        Make a name suitable for a series cover.

        Example:
            Exercise BaseNameGenerator.make series image name through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param series_row: Value supplied for series row under the utility contract.
        :param cover_id: Value supplied for cover id under the utility contract.
        :param extension: Value supplied for extension under the utility contract.
        :return: The normalized value, metadata record, path, stream result or collection
            described above.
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
        Make a name for a creator image.

        Example:
            Exercise BaseNameGenerator.make creator image name through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param creator_row: Value supplied for creator row under the utility contract.
        :param cover_id: Value supplied for cover id under the utility contract.
        :param extension: Value supplied for extension under the utility contract.
        :return: The normalized value, metadata record, path, stream result or collection
            described above.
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
        Make a name from a cover row for a generic image associated with that creator.

        Example:
            Exercise BaseNameGenerator.make generic image name through a consuming regression::

                python -m pytest -q tests/plugins/test_plugin_base.py


        :param cover_row: Value supplied for cover row under the utility contract.
        :return: The normalized value, metadata record, path, stream result or collection
            described above.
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
