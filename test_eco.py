import unittest
from unittest.mock import Mock, patch
from streamlit.testing.v1 import AppTest
from eco import credentials, orders, lookup, export, InputError

BLOCK = 'username = "u"\npassword = "p"\nsecurity_token = "s"\ndomain = "test"'
DATA = "Order Number\tCustomer Number\tSite\n100000001\t20000001\tdior_gb"


def record(gid):
    return {"System_Consumer__c": gid, "System_Identifier__c": "20000001"}


class Tests(unittest.TestCase):
    def test_form(self):
        with patch("simple_salesforce.Salesforce") as sf:
            sf.return_value.query_all_iter.return_value = [record("001000000000001AAA")]
            ui = AppTest.from_file("app.py").run()
            ui.text_input[0].set_value(BLOCK.replace("\n", ""))
            ui.text_area[0].set_value(DATA)
            ui.button[0].click().run()
            self.assertFalse(ui.exception)
            sf.assert_called_once_with(**credentials(BLOCK))
            self.assertEqual(ui.session_state.results[0][0][-1], "001000000000001AAA")
            self.assertIn("'ECOMMERCE20000001GB'", sf.return_value.query_all_iter.call_args.args[0])
            ui.button[1].click().run()
            self.assertNotIn("results", ui.session_state)

    def test_markets(self):
        sf = Mock()
        sf.query_all_iter.side_effect = [[record("A")], [record("B")]]
        rows = orders(DATA + "\n2\t20000001\tdior_fr\n3\t20000001\tdior_gb\n4\t004\tdior_fr")
        result, conflicts = lookup(sf, rows)
        self.assertEqual([r[-1] for r in result], ["A", "B", "A", ""])
        self.assertIn("4;4;004;dior_fr;", export(result))
        self.assertEqual(conflicts, 0)
        sf.query_all_iter.side_effect = [[record("A"), record("B")]]
        self.assertEqual(lookup(sf, rows[:1])[1], 1)

    def test_batches(self):
        sf = Mock()
        sf.query_all_iter.return_value = []
        lookup(sf, orders("\n".join(f"{i};{i};dior_fr" for i in range(217))))
        self.assertEqual(sf.query_all_iter.call_count, 3)

    def test_invalid(self):
        for row in ["1;;dior_fr", "1;2' OR;dior_fr"]:
            self.assertRaises(InputError, orders, row)
        self.assertRaises(InputError, credentials, BLOCK.replace("test", "example.org"))

