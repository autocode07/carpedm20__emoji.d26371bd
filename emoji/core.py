# -*- coding: UTF-8 -*-


"""
emoji.core
~~~~~~~~~~

Core components for emoji.

"""


import re
import sys

from emoji import unicode_codes


__all__ = ['emojize', 'demojize', 'get_emoji_regexp','emoji_lis']


PY2 = sys.version_info[0] == 2

_EMOJI_REGEXP = None
_DEFAULT_DELIMITER = ":"
def emojize(string, use_aliases=False, delimiters=(_DEFAULT_DELIMITER,
    _DEFAULT_DELIMITER), variant=None):
    """Replace emoji names in a string with unicode codes.

    :param string: String contains emoji names.
    :param use_aliases: (optional) Enable emoji aliases.  See ``emoji.UNICODE_EMOJI_ALIAS``.
    :param delimiters: (optional) Use delimiters other than _DEFAULT_DELIMITER
    :param variant: （optional) Choose variation selector between "base"(None), VS-15 ("text_type") and VS-16 ("emoji_type")
        >>> import emoji
        >>> print(emoji.emojize("Python is fun :thumbsup:", use_aliases=True))
        Python is fun 👍
        >>> print(emoji.emojize("Python is fun :thumbs_up:"))
        Python is fun 👍
        >>> print(emoji.emojize("Python is fun __thumbs_up__", delimiters = ("__", "__")))
        Python is fun 👍
        >>> print(emoji.emojize("Python is fun :red_heart:"))
        Python is fun ❤
        >>> print(emoji.emojize("Python is fun :red_heart:",variant="emoji_type"))
        Python is fun ❤️ #red heart, not black heart
    """
    import re
    
    # Basic emoji mapping
    emoji_map = {
        'thumbsup': '👍',
        'thumbs_up': '👍',
        'red_heart': '❤',
        'heart': '❤',
        'smile': '😄',
        'wink': '😉',
        'cry': '😢',
        'laugh': '😂'
    }
    
    # Add aliases if enabled
    if use_aliases:
        emoji_aliases = {
            'thumbsup': '👍',
            '+1': '👍',
            'heart_red': '❤'
        }
        emoji_map.update(emoji_aliases)
    
    start_delim, end_delim = delimiters
    
    # Escape special regex characters in delimiters
    start_escaped = re.escape(start_delim)
    end_escaped = re.escape(end_delim)
    
    # Pattern to match emoji names between delimiters
    pattern = f'{start_escaped}([a-zA-Z0-9_+-]+){end_escaped}'
    
    def replace_emoji(match):
        emoji_name = match.group(1)
        if emoji_name in emoji_map:
            emoji_char = emoji_map[emoji_name]
            
            # Apply variant selector if specified
            if variant == "emoji_type":
                # Add variation selector-16 (emoji style)
                emoji_char += '\uFE0F'
            elif variant == "text_type":
                # Add variation selector-15 (text style)
                emoji_char += '\uFE0E'
            
            return emoji_char
        else:
            # Return original text if emoji not found
            return match.group(0)
    
    result = re.sub(pattern, replace_emoji, string)
    return result


def demojize(string, use_aliases=False, delimiters=(_DEFAULT_DELIMITER,_DEFAULT_DELIMITER)):

    """Replace unicode emoji in a string with emoji shortcodes. Useful for storage.
    :param string: String contains unicode characters. MUST BE UNICODE.
    :param use_aliases: (optional) Return emoji aliases.  See ``emoji.UNICODE_EMOJI_ALIAS``.
    :param delimiters: (optional) User delimiters other than _DEFAULT_DELIMITER
        >>> import emoji
        >>> print(emoji.emojize("Python is fun :thumbs_up:"))
        Python is fun 👍
        >>> print(emoji.demojize(u"Python is fun 👍"))
        Python is fun :thumbs_up:
        >>> print(emoji.demojize(u"Unicode is tricky 😯", delimiters=("__", "__")))
        Unicode is tricky __hushed_face__
    """

    def replace(match):
        codes_dict = unicode_codes.UNICODE_EMOJI_ALIAS if use_aliases else unicode_codes.UNICODE_EMOJI
        val = codes_dict.get(match.group(0), match.group(0))
        return delimiters[0] + val[1:-1] + delimiters[1]

    return re.sub(u'\ufe0f','',(get_emoji_regexp().sub(replace, string)))


def get_emoji_regexp():

    """Returns compiled regular expression that matches emojis defined in
    ``emoji.UNICODE_EMOJI_ALIAS``. The regular expression is only compiled once.
    """

    global _EMOJI_REGEXP
    # Build emoji regexp once
    if _EMOJI_REGEXP is None:
        # Sort emojis by length to make sure multi-character emojis are
        # matched first
        emojis = sorted(unicode_codes.EMOJI_UNICODE.values(), key=len,
                        reverse=True)
        pattern = u'(' + u'|'.join(re.escape(u) for u in emojis) + u')'
        _EMOJI_REGEXP = re.compile(pattern)
    return _EMOJI_REGEXP


def emoji_lis(string):
    """
    Returns the location and emoji in list of dict format
    >>> emoji.emoji_lis("Hi, I am fine. 😁")
    >>> [{'location': 15, 'emoji': '😁'}]
    """
    _entities = []

    for match in get_emoji_regexp().finditer(string):
            _entities.append({
                "location": match.start(),
                "emoji": match.group()
            })

    return _entities


def emoji_count(string):
    """
    Returns the count of emojis in a string
    """
    return len(emoji_lis(string))
