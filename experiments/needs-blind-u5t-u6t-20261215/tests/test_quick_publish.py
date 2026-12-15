from unittest import TestCase
import quick_publish as publisher
from unittest.mock import patch

class PublishTest(TestCase):
    def test_invalid_ref(self):
        with patch('sys.argv',['quick_publish','--name','../other']),patch('subprocess.check_output') as ssh:
            with self.assertRaises(RuntimeError):publisher.main()
            ssh.assert_not_called()
    def test_tar_validation(self):
        import io,tarfile
        b=io.BytesIO()
        with tarfile.open(fileobj=b,mode='w') as arc:
            arc.addfile(tarfile.TarInfo('../x'))
        with self.assertRaises(RuntimeError):publisher.unpack(b.getvalue(),'sample')
