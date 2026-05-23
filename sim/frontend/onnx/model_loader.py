import os
from typing import Union, Text, IO, Optional, cast, TypeVar, Any
from six import string_types
import google.protobuf.message
from onnx.in_pb2 import ModelProto

def _load_bytes(f):
    if hasattr(f,'read') and callable(cast(IO[bytes],f).read):
        s = cast(IO[bytes],f).read()
    else:
        with open(cast(Text,f),'rb') as readable:
            s = readable.read()
    return s

def load_model(f):
    s = _load_bytes(f)
    proto = ModelProto()
    decoded = cast(Optional[int], proto.ParseFromString(s))
    if decoded is not None and decoded != len(s):
        raise google.protobuf.message.DecodeError(
            "Protobuf decoding consumed too few bytes: {} out of {}".format(
                decoded, len(s)))
    return proto.graph.node
