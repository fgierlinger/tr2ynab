# pylint: disable=missing-function-docstring,missing-module-docstring
import os
from tempfile import mkstemp

from pytest import raises
from tr2ynab.tr2ynab import (convert_value_string_to_milliunits, Settings,
                             Transaction, build_import_ids)


def test_config_early_load():
    assert raises(RuntimeError, Settings.get)


def test_convert_value_string_to_milliunits():

    assert convert_value_string_to_milliunits("1,234.56") == 1234560
    assert convert_value_string_to_milliunits("1,234") == 1234000
    assert convert_value_string_to_milliunits("0.99") == 990
    assert convert_value_string_to_milliunits("100") == 100000
    assert convert_value_string_to_milliunits("12,345,678.901") == 12345678901
    assert convert_value_string_to_milliunits("-40.28") == -40280
    assert convert_value_string_to_milliunits("0") == 0
    assert convert_value_string_to_milliunits("-0.01") == -10
    assert convert_value_string_to_milliunits("-1,234.5") == -1234500


def test_config_load():
    tempfile = mkstemp()[1]
    with open(tempfile, "w", encoding='utf-8') as f:
        f.write("""
# -*- coding: utf-8 -*-
[main]
last_import_file = ./last_import_timestamp.txt

[TradeRepublic]
phone_no = +491234567890
pin = 1234

[YNAB]
budget_id = test_budget_id
access_token = test_access_token
account_id = test_account_id

""")
    Settings.load(tempfile)
    assert Settings.get().config['main']['last_import_file'] == "./last_import_timestamp.txt"
    assert Settings.get().config.get('TradeRepublic', 'phone_no') == "+491234567890"
    assert Settings.get().config.get('TradeRepublic', 'pin') == "1234"
    assert Settings.get().config.get('YNAB', 'budget_id') == "test_budget_id"
    assert Settings.get().config.get('YNAB', 'access_token') == "test_access_token"
    assert Settings.get().config.get('YNAB', 'account_id') == "test_account_id"
    os.remove(tempfile)


def _tx(date, value, type_="Dividend", note="ETF"):
    return Transaction(Date=date, Type=type_, Value=value, Note=note, ISIN=None,
                       ISIN2=None, Shares=None, Shares2=None, Fees=None, Taxes=None)


def test_build_import_ids_are_stable_and_distinct():
    txs = [_tx("2026-12-29T09:41:46", "32.10"),
           _tx("2026-12-29T09:41:46", "32.10"),
           _tx("2026-12-29T10:00:00", "-5")]
    ids = build_import_ids(txs)
    assert ids == ["TR2YNAB:32100:2026-12-29:1",
                   "TR2YNAB:32100:2026-12-29:2",
                   "TR2YNAB:-5000:2026-12-29:1"]
    assert build_import_ids(txs) == ids
    assert all(len(i) <= 36 for i in ids)
