# Supported Types

<!-- Generated from supported type cases. Regenerate instead of editing rows. -->

These
[supported cases](https://github.com/csabanty/pydantic_to/blob/main/tests/pydantic_to_fixtures/supported_type_cases.py)
are covered by tests, with their expected classifications shown below.

<!-- markdownlint-disable MD033 -->

<!-- Disable to use HTML. -->

<div class="supported-types-table" role="region" aria-label="Supported Types" tabindex="0">
<table>
<thead>
<tr>
<th scope="col">Label</th>
<th scope="col">Case</th>
<th scope="col">Type Hint</th>
<th scope="col">Unwrapped Type</th>
<th scope="col">Matches</th>
</tr>
</thead>
<tbody>
<tr>
<td>Any</td>
<td><code>any_value</code></td>
<td><code>typing.Any</code></td>
<td><code>typing.Any</code></td>
<td>any</td>
</tr>
<tr>
<td>Bool</td>
<td><code>bool_value</code></td>
<td><code>bool</code></td>
<td><code>bool</code></td>
<td>bool</td>
</tr>
<tr>
<td>Bytes</td>
<td><code>bytes_value</code></td>
<td><code>bytes</code></td>
<td><code>bytes</code></td>
<td>bytes, collection, iterable, sequence</td>
</tr>
<tr>
<td>Callable</td>
<td><code>callable_value</code></td>
<td><code>collections.abc.Callable[[int], str]</code></td>
<td><code>collections.abc.Callable[[int], str]</code></td>
<td>callable</td>
</tr>
<tr>
<td>Complex</td>
<td><code>complex_value</code></td>
<td><code>complex</code></td>
<td><code>complex</code></td>
<td>complex, numeric</td>
</tr>
<tr>
<td>Computed Integer Field</td>
<td><code>computed_int</code></td>
<td><code>int</code></td>
<td><code>int</code></td>
<td>int, numeric</td>
</tr>
<tr>
<td>Computed String Field</td>
<td><code>computed_str</code></td>
<td><code>str</code></td>
<td><code>str</code></td>
<td>collection, iterable, sequence, str</td>
</tr>
<tr>
<td>Custom Class</td>
<td><code>custom_class</code></td>
<td><code>class</code></td>
<td><code>class</code></td>
<td>None</td>
</tr>
<tr>
<td>Custom Generic</td>
<td><code>custom_generic</code></td>
<td><code>typing.Generic</code></td>
<td><code>typing.Generic</code></td>
<td>None</td>
</tr>
<tr>
<td>Date</td>
<td><code>date_value</code></td>
<td><code>datetime.date</code></td>
<td><code>datetime.date</code></td>
<td>date, date like</td>
</tr>
<tr>
<td>Datetime</td>
<td><code>datetime_value</code></td>
<td><code>datetime.datetime</code></td>
<td><code>datetime.datetime</code></td>
<td>date like, datetime</td>
</tr>
<tr>
<td>Decimal</td>
<td><code>decimal_value</code></td>
<td><code>decimal.Decimal</code></td>
<td><code>decimal.Decimal</code></td>
<td>decimal, decimal like, numeric</td>
</tr>
<tr>
<td>Deque</td>
<td><code>deque_value</code></td>
<td><code>collections.deque[str]</code></td>
<td><code>collections.deque[str]</code></td>
<td>collection, iterable, list like, sequence</td>
</tr>
<tr>
<td>Dict</td>
<td><code>dict_value</code></td>
<td><code>dict[str, int]</code></td>
<td><code>dict[str, int]</code></td>
<td>collection, dict, iterable, mapping</td>
</tr>
<tr>
<td>Discriminated Union</td>
<td><code>discriminated_union</code></td>
<td><code>Annotated[Cat | Dog, Field(discriminator=&#x27;kind&#x27;)]</code></td>
<td><code>Cat | Dog</code></td>
<td>union</td>
</tr>
<tr>
<td>Enum</td>
<td><code>enum_value</code></td>
<td><code>enum.Enum</code></td>
<td><code>enum.Enum</code></td>
<td>collection, enum, iterable, sequence, str</td>
</tr>
<tr>
<td>Flag</td>
<td><code>flag_value</code></td>
<td><code>enum.Flag</code></td>
<td><code>enum.Flag</code></td>
<td>collection, enum, iterable</td>
</tr>
<tr>
<td>Float</td>
<td><code>float_value</code></td>
<td><code>float</code></td>
<td><code>float</code></td>
<td>float, numeric</td>
</tr>
<tr>
<td>Fraction</td>
<td><code>fraction_value</code></td>
<td><code>fractions.Fraction</code></td>
<td><code>fractions.Fraction</code></td>
<td>decimal like, numeric</td>
</tr>
<tr>
<td>Frozen Set</td>
<td><code>frozenset_value</code></td>
<td><code>frozenset[str]</code></td>
<td><code>frozenset[str]</code></td>
<td>collection, frozenset, iterable, set like</td>
</tr>
<tr>
<td>Hashable</td>
<td><code>hashable_value</code></td>
<td><code>collections.Hashable</code></td>
<td><code>collections.Hashable</code></td>
<td>None</td>
</tr>
<tr>
<td>Int</td>
<td><code>int_value</code></td>
<td><code>int</code></td>
<td><code>int</code></td>
<td>int, numeric</td>
</tr>
<tr>
<td>Int Enum</td>
<td><code>int_enum</code></td>
<td><code>enum.IntEnum</code></td>
<td><code>enum.IntEnum</code></td>
<td>enum, int, numeric</td>
</tr>
<tr>
<td>Int Flag</td>
<td><code>int_flag</code></td>
<td><code>enum.IntFlag</code></td>
<td><code>enum.IntFlag</code></td>
<td>collection, enum, int, iterable, numeric</td>
</tr>
<tr>
<td>IPv4 Address</td>
<td><code>ipv4_address</code></td>
<td><code>ipaddress.IPv4Address</code></td>
<td><code>ipaddress.IPv4Address</code></td>
<td>ip address</td>
</tr>
<tr>
<td>IPv4 Interface</td>
<td><code>ipv4_interface</code></td>
<td><code>ipaddress.IPv4Interface</code></td>
<td><code>ipaddress.IPv4Interface</code></td>
<td>ip interface, serialized str</td>
</tr>
<tr>
<td>IPv4 Network</td>
<td><code>ipv4_network</code></td>
<td><code>ipaddress.IPv4Network</code></td>
<td><code>ipaddress.IPv4Network</code></td>
<td>ip network, iterable</td>
</tr>
<tr>
<td>IPv6 Address</td>
<td><code>ipv6_address</code></td>
<td><code>ipaddress.IPv6Address</code></td>
<td><code>ipaddress.IPv6Address</code></td>
<td>ip address</td>
</tr>
<tr>
<td>IPv6 Interface</td>
<td><code>ipv6_interface</code></td>
<td><code>ipaddress.IPv6Interface</code></td>
<td><code>ipaddress.IPv6Interface</code></td>
<td>ip interface, serialized str</td>
</tr>
<tr>
<td>IPv6 Network</td>
<td><code>ipv6_network</code></td>
<td><code>ipaddress.IPv6Network</code></td>
<td><code>ipaddress.IPv6Network</code></td>
<td>ip network, iterable</td>
</tr>
<tr>
<td>Iterable</td>
<td><code>iterable_value</code></td>
<td><code>collections.abc.Iterable[str]</code></td>
<td><code>collections.abc.Iterable[str]</code></td>
<td>iterable, list like</td>
</tr>
<tr>
<td>List</td>
<td><code>list_value</code></td>
<td><code>list[str]</code></td>
<td><code>list[str]</code></td>
<td>collection, iterable, list, list like, sequence</td>
</tr>
<tr>
<td>Literal</td>
<td><code>literal_value</code></td>
<td><code>typing.Literal[&#x27;active&#x27;, &#x27;closed&#x27;]</code></td>
<td><code>typing.Literal[&#x27;active&#x27;, &#x27;closed&#x27;]</code></td>
<td>literal</td>
</tr>
<tr>
<td>Mapping</td>
<td><code>mapping_value</code></td>
<td><code>collections.abc.Mapping[str, int]</code></td>
<td><code>collections.abc.Mapping[str, int]</code></td>
<td>collection, iterable, mapping</td>
</tr>
<tr>
<td>Mutable Mapping</td>
<td><code>mutable_mapping</code></td>
<td><code>collections.abc.MutableMapping[str, int]</code></td>
<td><code>collections.abc.MutableMapping[str, int]</code></td>
<td>collection, iterable, mapping</td>
</tr>
<tr>
<td>Mutable Sequence</td>
<td><code>mutable_sequence</code></td>
<td><code>collections.abc.MutableSequence[str]</code></td>
<td><code>collections.abc.MutableSequence[str]</code></td>
<td>collection, iterable, list like, sequence</td>
</tr>
<tr>
<td>Named Tuple</td>
<td><code>named_tuple</code></td>
<td><code>typing.NamedTuple</code></td>
<td><code>typing.NamedTuple</code></td>
<td>collection, iterable, sequence</td>
</tr>
<tr>
<td>Nested Dict List</td>
<td><code>nested_dict_list</code></td>
<td><code>list[list[dict[str, list[int]]]]</code></td>
<td><code>list[list[dict[str, list[int]]]]</code></td>
<td>collection, iterable, list, list like, sequence</td>
</tr>
<tr>
<td>New Type</td>
<td><code>new_type</code></td>
<td><code>typing.NewType</code></td>
<td><code>int</code></td>
<td>int, numeric</td>
</tr>
<tr>
<td>None</td>
<td><code>none_value</code></td>
<td><code>NoneType</code></td>
<td><code>NoneType</code></td>
<td>None</td>
</tr>
<tr>
<td>Optional Int</td>
<td><code>optional_int</code></td>
<td><code>typing.Optional[int]</code></td>
<td><code>int</code></td>
<td>int, numeric</td>
</tr>
<tr>
<td>Ordered Dict</td>
<td><code>ordered_dict</code></td>
<td><code>collections.OrderedDict[str, int]</code></td>
<td><code>collections.OrderedDict[str, int]</code></td>
<td>collection, iterable, mapping</td>
</tr>
<tr>
<td>Path</td>
<td><code>path_value</code></td>
<td><code>pathlib.Path</code></td>
<td><code>pathlib.Path</code></td>
<td>path</td>
</tr>
<tr>
<td>Path Like</td>
<td><code>path_like</code></td>
<td><code>os.PathLike[str]</code></td>
<td><code>os.PathLike[str]</code></td>
<td>path</td>
</tr>
<tr>
<td>Pattern</td>
<td><code>pattern_value</code></td>
<td><code>re.Pattern[str]</code></td>
<td><code>re.Pattern[str]</code></td>
<td>serialized str</td>
</tr>
<tr>
<td>Pure Path</td>
<td><code>pure_path</code></td>
<td><code>pathlib.PurePath</code></td>
<td><code>pathlib.PurePath</code></td>
<td>path</td>
</tr>
<tr>
<td>Pydantic AMQP DSN</td>
<td><code>amqp_dsn</code></td>
<td><code>pydantic.AmqpDsn</code></td>
<td><code>pydantic.AmqpDsn</code></td>
<td>url</td>
</tr>
<tr>
<td>Pydantic Any HTTP URL</td>
<td><code>any_http_url</code></td>
<td><code>pydantic.AnyHttpUrl</code></td>
<td><code>pydantic.AnyHttpUrl</code></td>
<td>url</td>
</tr>
<tr>
<td>Pydantic Any URL</td>
<td><code>any_url</code></td>
<td><code>pydantic.AnyUrl</code></td>
<td><code>pydantic.AnyUrl</code></td>
<td>url</td>
</tr>
<tr>
<td>Pydantic Any Websocket URL</td>
<td><code>any_websocket_url</code></td>
<td><code>pydantic.AnyWebsocketUrl</code></td>
<td><code>pydantic.AnyWebsocketUrl</code></td>
<td>url</td>
</tr>
<tr>
<td>Pydantic Aware Datetime</td>
<td><code>aware_datetime</code></td>
<td><code>pydantic.AwareDatetime</code></td>
<td><code>pydantic.AwareDatetime</code></td>
<td>date like, datetime</td>
</tr>
<tr>
<td>Pydantic Base Model</td>
<td><code>base_model</code></td>
<td><code>pydantic.BaseModel</code></td>
<td><code>pydantic.BaseModel</code></td>
<td>iterable, pydantic, typing slop model</td>
</tr>
<tr>
<td>Pydantic Base64 Bytes</td>
<td><code>base64_bytes</code></td>
<td><code>pydantic.Base64Bytes</code></td>
<td><code>bytes</code></td>
<td>bytes, collection, iterable, sequence</td>
</tr>
<tr>
<td>Pydantic Base64 Str</td>
<td><code>base64_str</code></td>
<td><code>pydantic.Base64Str</code></td>
<td><code>str</code></td>
<td>collection, iterable, sequence, str</td>
</tr>
<tr>
<td>Pydantic Base64 URL Bytes</td>
<td><code>base64_url_bytes</code></td>
<td><code>pydantic.Base64UrlBytes</code></td>
<td><code>bytes</code></td>
<td>bytes, collection, iterable, sequence</td>
</tr>
<tr>
<td>Pydantic Base64 URL Str</td>
<td><code>base64_url_str</code></td>
<td><code>pydantic.Base64UrlStr</code></td>
<td><code>str</code></td>
<td>collection, iterable, sequence, str</td>
</tr>
<tr>
<td>Pydantic Byte Size</td>
<td><code>byte_size</code></td>
<td><code>pydantic.ByteSize</code></td>
<td><code>pydantic.ByteSize</code></td>
<td>int, numeric</td>
</tr>
<tr>
<td>Pydantic Clickhouse DSN</td>
<td><code>clickhouse_dsn</code></td>
<td><code>pydantic.ClickHouseDsn</code></td>
<td><code>pydantic.ClickHouseDsn</code></td>
<td>url</td>
</tr>
<tr>
<td>Pydantic Cockroach DSN</td>
<td><code>cockroach_dsn</code></td>
<td><code>pydantic.CockroachDsn</code></td>
<td><code>pydantic.CockroachDsn</code></td>
<td>url</td>
</tr>
<tr>
<td>Pydantic Constrained Bytes</td>
<td><code>conbytes_value</code></td>
<td><code>pydantic.conbytes(min_length=1)</code></td>
<td><code>bytes</code></td>
<td>bytes, collection, iterable, sequence</td>
</tr>
<tr>
<td>Pydantic Constrained Date</td>
<td><code>condate_value</code></td>
<td><code>pydantic.condate()</code></td>
<td><code>datetime.date</code></td>
<td>date, date like</td>
</tr>
<tr>
<td>Pydantic Constrained Decimal</td>
<td><code>condecimal_value</code></td>
<td><code>pydantic.condecimal(gt=0)</code></td>
<td><code>decimal.Decimal</code></td>
<td>decimal, decimal like, numeric</td>
</tr>
<tr>
<td>Pydantic Constrained Float</td>
<td><code>confloat_value</code></td>
<td><code>pydantic.confloat(gt=0)</code></td>
<td><code>float</code></td>
<td>float, numeric</td>
</tr>
<tr>
<td>Pydantic Constrained Frozen Set</td>
<td><code>confrozenset_value</code></td>
<td><code>pydantic.confrozenset(str, min_length=1)</code></td>
<td><code>frozenset[str]</code></td>
<td>collection, frozenset, iterable, set like</td>
</tr>
<tr>
<td>Pydantic Constrained Integer</td>
<td><code>conint_value</code></td>
<td><code>pydantic.conint(gt=0)</code></td>
<td><code>int</code></td>
<td>int, numeric</td>
</tr>
<tr>
<td>Pydantic Constrained List</td>
<td><code>conlist_value</code></td>
<td><code>pydantic.conlist(str, min_length=1)</code></td>
<td><code>list[str]</code></td>
<td>collection, iterable, list, list like, sequence</td>
</tr>
<tr>
<td>Pydantic Constrained Set</td>
<td><code>conset_value</code></td>
<td><code>pydantic.conset(int, min_length=1)</code></td>
<td><code>set[int]</code></td>
<td>collection, iterable, set, set like</td>
</tr>
<tr>
<td>Pydantic Constrained String</td>
<td><code>constr_value</code></td>
<td><code>pydantic.constr(min_length=1)</code></td>
<td><code>str</code></td>
<td>collection, iterable, sequence, str</td>
</tr>
<tr>
<td>Pydantic Dataclass</td>
<td><code>pydantic_dataclass</code></td>
<td><code>pydantic.dataclasses.dataclass</code></td>
<td><code>pydantic.dataclasses.dataclass</code></td>
<td>dataclass, typing slop model</td>
</tr>
<tr>
<td>Pydantic Directory Path</td>
<td><code>directory_path</code></td>
<td><code>pydantic.DirectoryPath</code></td>
<td><code>pathlib.Path</code></td>
<td>path</td>
</tr>
<tr>
<td>Pydantic Encoded Bytes</td>
<td><code>encoded_bytes</code></td>
<td><code>Annotated[bytes, pydantic.EncodedBytes(encoder=pydantic.Base64Encoder)]</code></td>
<td><code>bytes</code></td>
<td>bytes, collection, iterable, sequence</td>
</tr>
<tr>
<td>Pydantic Encoded Str</td>
<td><code>encoded_str</code></td>
<td><code>Annotated[str, pydantic.EncodedStr(encoder=pydantic.Base64Encoder)]</code></td>
<td><code>str</code></td>
<td>collection, iterable, sequence, str</td>
</tr>
<tr>
<td>Pydantic File Path</td>
<td><code>file_path</code></td>
<td><code>pydantic.FilePath</code></td>
<td><code>pathlib.Path</code></td>
<td>path</td>
</tr>
<tr>
<td>Pydantic File URL</td>
<td><code>file_url</code></td>
<td><code>pydantic.FileUrl</code></td>
<td><code>pydantic.FileUrl</code></td>
<td>url</td>
</tr>
<tr>
<td>Pydantic Finite Float</td>
<td><code>finite_float</code></td>
<td><code>pydantic.FiniteFloat</code></td>
<td><code>float</code></td>
<td>float, numeric</td>
</tr>
<tr>
<td>Pydantic Ftp URL</td>
<td><code>ftp_url</code></td>
<td><code>pydantic.FtpUrl</code></td>
<td><code>pydantic.FtpUrl</code></td>
<td>url</td>
</tr>
<tr>
<td>Pydantic Future Date</td>
<td><code>future_date</code></td>
<td><code>pydantic.FutureDate</code></td>
<td><code>pydantic.FutureDate</code></td>
<td>date, date like</td>
</tr>
<tr>
<td>Pydantic Future Datetime</td>
<td><code>future_datetime</code></td>
<td><code>pydantic.FutureDatetime</code></td>
<td><code>pydantic.FutureDatetime</code></td>
<td>date like, datetime</td>
</tr>
<tr>
<td>Pydantic Generic Model</td>
<td><code>generic_model</code></td>
<td><code>pydantic.BaseModel</code></td>
<td><code>pydantic.BaseModel</code></td>
<td>iterable, pydantic, typing slop model</td>
</tr>
<tr>
<td>Pydantic HTTP URL</td>
<td><code>http_url</code></td>
<td><code>pydantic.HttpUrl</code></td>
<td><code>pydantic.HttpUrl</code></td>
<td>url</td>
</tr>
<tr>
<td>Pydantic Import String</td>
<td><code>import_string</code></td>
<td><code>Annotated[Any, pydantic.ImportString]</code></td>
<td><code>typing.Any</code></td>
<td>any</td>
</tr>
<tr>
<td>Pydantic IPv Any Address</td>
<td><code>ipv_any_address</code></td>
<td><code>pydantic.IPvAnyAddress</code></td>
<td><code>pydantic.IPvAnyAddress</code></td>
<td>ip address</td>
</tr>
<tr>
<td>Pydantic IPv Any Interface</td>
<td><code>ipv_any_interface</code></td>
<td><code>pydantic.IPvAnyInterface</code></td>
<td><code>pydantic.IPvAnyInterface</code></td>
<td>ip interface, serialized str</td>
</tr>
<tr>
<td>Pydantic IPv Any Network</td>
<td><code>ipv_any_network</code></td>
<td><code>pydantic.IPvAnyNetwork</code></td>
<td><code>pydantic.IPvAnyNetwork</code></td>
<td>ip network</td>
</tr>
<tr>
<td>Pydantic JSON Typed</td>
<td><code>json_typed</code></td>
<td><code>pydantic.Json[str]</code></td>
<td><code>str</code></td>
<td>collection, iterable, sequence, str</td>
</tr>
<tr>
<td>Pydantic Kafka DSN</td>
<td><code>kafka_dsn</code></td>
<td><code>pydantic.KafkaDsn</code></td>
<td><code>pydantic.KafkaDsn</code></td>
<td>url</td>
</tr>
<tr>
<td>Pydantic Mariadb DSN</td>
<td><code>mariadb_dsn</code></td>
<td><code>pydantic.MariaDBDsn</code></td>
<td><code>pydantic.MariaDBDsn</code></td>
<td>url</td>
</tr>
<tr>
<td>Pydantic Mongo DSN</td>
<td><code>mongo_dsn</code></td>
<td><code>pydantic.MongoDsn</code></td>
<td><code>pydantic.MongoDsn</code></td>
<td>url</td>
</tr>
<tr>
<td>Pydantic Mysql DSN</td>
<td><code>mysql_dsn</code></td>
<td><code>pydantic.MySQLDsn</code></td>
<td><code>pydantic.MySQLDsn</code></td>
<td>url</td>
</tr>
<tr>
<td>Pydantic Naive Datetime</td>
<td><code>naive_datetime</code></td>
<td><code>pydantic.NaiveDatetime</code></td>
<td><code>pydantic.NaiveDatetime</code></td>
<td>date like, datetime</td>
</tr>
<tr>
<td>Pydantic Nats DSN</td>
<td><code>nats_dsn</code></td>
<td><code>pydantic.NatsDsn</code></td>
<td><code>pydantic.NatsDsn</code></td>
<td>url</td>
</tr>
<tr>
<td>Pydantic Negative Float</td>
<td><code>negative_float</code></td>
<td><code>pydantic.NegativeFloat</code></td>
<td><code>float</code></td>
<td>float, numeric</td>
</tr>
<tr>
<td>Pydantic Negative Int</td>
<td><code>negative_int</code></td>
<td><code>pydantic.NegativeInt</code></td>
<td><code>int</code></td>
<td>int, numeric</td>
</tr>
<tr>
<td>Pydantic New Path</td>
<td><code>new_path</code></td>
<td><code>pydantic.NewPath</code></td>
<td><code>pathlib.Path</code></td>
<td>path</td>
</tr>
<tr>
<td>Pydantic Non Negative Float</td>
<td><code>non_negative_float</code></td>
<td><code>pydantic.NonNegativeFloat</code></td>
<td><code>float</code></td>
<td>float, numeric</td>
</tr>
<tr>
<td>Pydantic Non Negative Int</td>
<td><code>non_negative_int</code></td>
<td><code>pydantic.NonNegativeInt</code></td>
<td><code>int</code></td>
<td>int, numeric</td>
</tr>
<tr>
<td>Pydantic Non Positive Float</td>
<td><code>non_positive_float</code></td>
<td><code>pydantic.NonPositiveFloat</code></td>
<td><code>float</code></td>
<td>float, numeric</td>
</tr>
<tr>
<td>Pydantic Non Positive Int</td>
<td><code>non_positive_int</code></td>
<td><code>pydantic.NonPositiveInt</code></td>
<td><code>int</code></td>
<td>int, numeric</td>
</tr>
<tr>
<td>Pydantic Past Date</td>
<td><code>past_date</code></td>
<td><code>pydantic.PastDate</code></td>
<td><code>pydantic.PastDate</code></td>
<td>date, date like</td>
</tr>
<tr>
<td>Pydantic Past Datetime</td>
<td><code>past_datetime</code></td>
<td><code>pydantic.PastDatetime</code></td>
<td><code>pydantic.PastDatetime</code></td>
<td>date like, datetime</td>
</tr>
<tr>
<td>Pydantic Payment Card Number</td>
<td><code>payment_card_number</code></td>
<td><code>pydantic.PaymentCardNumber</code></td>
<td><code>pydantic.PaymentCardNumber</code></td>
<td>collection, iterable, sequence, str</td>
</tr>
<tr>
<td>Pydantic Positive Float</td>
<td><code>positive_float</code></td>
<td><code>pydantic.PositiveFloat</code></td>
<td><code>float</code></td>
<td>float, numeric</td>
</tr>
<tr>
<td>Pydantic Positive Int</td>
<td><code>positive_int</code></td>
<td><code>pydantic.PositiveInt</code></td>
<td><code>int</code></td>
<td>int, numeric</td>
</tr>
<tr>
<td>Pydantic Postgres DSN</td>
<td><code>postgres_dsn</code></td>
<td><code>pydantic.PostgresDsn</code></td>
<td><code>pydantic.PostgresDsn</code></td>
<td>url</td>
</tr>
<tr>
<td>Pydantic Redis DSN</td>
<td><code>redis_dsn</code></td>
<td><code>pydantic.RedisDsn</code></td>
<td><code>pydantic.RedisDsn</code></td>
<td>url</td>
</tr>
<tr>
<td>Pydantic Root Model</td>
<td><code>root_model</code></td>
<td><code>pydantic.RootModel[str]</code></td>
<td><code>pydantic.RootModel[str]</code></td>
<td>iterable</td>
</tr>
<tr>
<td>Pydantic Secret Bytes</td>
<td><code>secret_bytes</code></td>
<td><code>pydantic.SecretBytes</code></td>
<td><code>pydantic.SecretBytes</code></td>
<td>secret</td>
</tr>
<tr>
<td>Pydantic Secret Generic</td>
<td><code>secret_generic</code></td>
<td><code>pydantic.Secret[str]</code></td>
<td><code>pydantic.types.Secret[str]</code></td>
<td>secret</td>
</tr>
<tr>
<td>Pydantic Secret Str</td>
<td><code>secret_str</code></td>
<td><code>pydantic.SecretStr</code></td>
<td><code>pydantic.SecretStr</code></td>
<td>secret</td>
</tr>
<tr>
<td>Pydantic Snowflake DSN</td>
<td><code>snowflake_dsn</code></td>
<td><code>pydantic.SnowflakeDsn</code></td>
<td><code>pydantic.SnowflakeDsn</code></td>
<td>url</td>
</tr>
<tr>
<td>Pydantic Socket Path</td>
<td><code>socket_path</code></td>
<td><code>pydantic.SocketPath</code></td>
<td><code>pathlib.Path</code></td>
<td>path</td>
</tr>
<tr>
<td>Pydantic Strict Bool</td>
<td><code>strict_bool</code></td>
<td><code>pydantic.StrictBool</code></td>
<td><code>bool</code></td>
<td>bool</td>
</tr>
<tr>
<td>Pydantic Strict Bytes</td>
<td><code>strict_bytes</code></td>
<td><code>pydantic.StrictBytes</code></td>
<td><code>bytes</code></td>
<td>bytes, collection, iterable, sequence</td>
</tr>
<tr>
<td>Pydantic Strict Float</td>
<td><code>strict_float</code></td>
<td><code>pydantic.StrictFloat</code></td>
<td><code>float</code></td>
<td>float, numeric</td>
</tr>
<tr>
<td>Pydantic Strict Int</td>
<td><code>strict_int</code></td>
<td><code>pydantic.StrictInt</code></td>
<td><code>int</code></td>
<td>int, numeric</td>
</tr>
<tr>
<td>Pydantic Strict Str</td>
<td><code>strict_str</code></td>
<td><code>pydantic.StrictStr</code></td>
<td><code>str</code></td>
<td>collection, iterable, sequence, str</td>
</tr>
<tr>
<td>Pydantic UUID1</td>
<td><code>uuid1</code></td>
<td><code>pydantic.UUID1</code></td>
<td><code>uuid.UUID</code></td>
<td>serialized str</td>
</tr>
<tr>
<td>Pydantic UUID3</td>
<td><code>uuid3</code></td>
<td><code>pydantic.UUID3</code></td>
<td><code>uuid.UUID</code></td>
<td>serialized str</td>
</tr>
<tr>
<td>Pydantic UUID4</td>
<td><code>uuid4</code></td>
<td><code>pydantic.UUID4</code></td>
<td><code>uuid.UUID</code></td>
<td>serialized str</td>
</tr>
<tr>
<td>Pydantic UUID5</td>
<td><code>uuid5</code></td>
<td><code>pydantic.UUID5</code></td>
<td><code>uuid.UUID</code></td>
<td>serialized str</td>
</tr>
<tr>
<td>Pydantic UUID6</td>
<td><code>uuid6</code></td>
<td><code>pydantic.UUID6</code></td>
<td><code>uuid.UUID</code></td>
<td>serialized str</td>
</tr>
<tr>
<td>Pydantic UUID7</td>
<td><code>uuid7</code></td>
<td><code>pydantic.UUID7</code></td>
<td><code>uuid.UUID</code></td>
<td>serialized str</td>
</tr>
<tr>
<td>Pydantic UUID8</td>
<td><code>uuid8</code></td>
<td><code>pydantic.UUID8</code></td>
<td><code>uuid.UUID</code></td>
<td>serialized str</td>
</tr>
<tr>
<td>Pydantic Websocket URL</td>
<td><code>websocket_url</code></td>
<td><code>pydantic.WebsocketUrl</code></td>
<td><code>pydantic.WebsocketUrl</code></td>
<td>url</td>
</tr>
<tr>
<td>Self Model</td>
<td><code>self_model</code></td>
<td><code>pydantic.BaseModel (typing.Self)</code></td>
<td><code>pydantic.BaseModel (typing.Self)</code></td>
<td>iterable, pydantic, typing slop model</td>
</tr>
<tr>
<td>Sequence</td>
<td><code>sequence_value</code></td>
<td><code>collections.abc.Sequence[str]</code></td>
<td><code>collections.abc.Sequence[str]</code></td>
<td>collection, iterable, list like, sequence</td>
</tr>
<tr>
<td>Set</td>
<td><code>set_value</code></td>
<td><code>set[str]</code></td>
<td><code>set[str]</code></td>
<td>collection, iterable, set, set like</td>
</tr>
<tr>
<td>Std Dataclass</td>
<td><code>std_dataclass</code></td>
<td><code>dataclasses.dataclass</code></td>
<td><code>dataclasses.dataclass</code></td>
<td>dataclass, typing slop model</td>
</tr>
<tr>
<td>Str</td>
<td><code>str_value</code></td>
<td><code>str</code></td>
<td><code>str</code></td>
<td>collection, iterable, sequence, str</td>
</tr>
<tr>
<td>Str Enum</td>
<td><code>str_enum</code></td>
<td><code>enum.StrEnum</code></td>
<td><code>enum.StrEnum</code></td>
<td>collection, enum, iterable, sequence, str</td>
</tr>
<tr>
<td>Time</td>
<td><code>time_value</code></td>
<td><code>datetime.time</code></td>
<td><code>datetime.time</code></td>
<td>serialized str</td>
</tr>
<tr>
<td>Timedelta</td>
<td><code>timedelta_value</code></td>
<td><code>datetime.timedelta</code></td>
<td><code>datetime.timedelta</code></td>
<td>serialized str</td>
</tr>
<tr>
<td>Tuple Heterogeneous</td>
<td><code>tuple_heterogeneous</code></td>
<td><code>tuple[str, int]</code></td>
<td><code>tuple[str, int]</code></td>
<td>collection, iterable, sequence</td>
</tr>
<tr>
<td>Tuple Homogeneous</td>
<td><code>tuple_homogeneous</code></td>
<td><code>tuple[str, ...]</code></td>
<td><code>tuple[str, ...]</code></td>
<td>collection, iterable, sequence</td>
</tr>
<tr>
<td>Type</td>
<td><code>type_value</code></td>
<td><code>type[str]</code></td>
<td><code>type[str]</code></td>
<td>None</td>
</tr>
<tr>
<td>Type Alias Mapping</td>
<td><code>type_alias_mapping</code></td>
<td><code>TypeAliasType(&#x27;ScoreMap&#x27;, dict[str, float])</code></td>
<td><code>dict[str, float]</code></td>
<td>collection, dict, iterable, mapping</td>
</tr>
<tr>
<td>Type Alias String</td>
<td><code>type_alias_str</code></td>
<td><code>TypeAliasType(&#x27;UserId&#x27;, Annotated[str, Field(min_length=1)])</code></td>
<td><code>str</code></td>
<td>collection, iterable, sequence, str</td>
</tr>
<tr>
<td>Type Var</td>
<td><code>type_var</code></td>
<td><code>typing.TypeVar</code></td>
<td><code>typing.TypeVar</code></td>
<td>type var</td>
</tr>
<tr>
<td>Typed Dict</td>
<td><code>typed_dict</code></td>
<td><code>typing.TypedDict</code></td>
<td><code>typing.TypedDict</code></td>
<td>typed dict, typing slop model</td>
</tr>
<tr>
<td>Typed Dict Annotated Optional</td>
<td><code>typed_dict_annotated</code></td>
<td><code>typing.Annotated[typing.TypedDict | None, &#x27;typed-dict&#x27;]</code></td>
<td><code>typing.TypedDict</code></td>
<td>typed dict, typing slop model</td>
</tr>
<tr>
<td>Typed Dict Inherited Keys</td>
<td><code>typed_dict_inherited</code></td>
<td><code>typing.TypedDict (Inherited)</code></td>
<td><code>typing.TypedDict</code></td>
<td>typed dict, typing slop model</td>
</tr>
<tr>
<td>Typed Dict List</td>
<td><code>typed_dict_list</code></td>
<td><code>list[typing.TypedDict]</code></td>
<td><code>list[typing.TypedDict]</code></td>
<td>collection, iterable, list, list like, sequence</td>
</tr>
<tr>
<td>Typed Dict Optional Keys</td>
<td><code>typed_dict_optional</code></td>
<td><code>typing.TypedDict (Required/NotRequired)</code></td>
<td><code>typing.TypedDict</code></td>
<td>typed dict, typing slop model</td>
</tr>
<tr>
<td>Union</td>
<td><code>union_value</code></td>
<td><code>int | str</code></td>
<td><code>int | str</code></td>
<td>union</td>
</tr>
<tr>
<td>Union Any</td>
<td><code>union_any</code></td>
<td><code>typing.Any | int</code></td>
<td><code>typing.Any | int</code></td>
<td>union</td>
</tr>
<tr>
<td>Union Bool Int</td>
<td><code>union_bool_int</code></td>
<td><code>bool | int</code></td>
<td><code>bool | int</code></td>
<td>union</td>
</tr>
<tr>
<td>Union Date Datetime</td>
<td><code>union_date_datetime</code></td>
<td><code>datetime.date | datetime.datetime</code></td>
<td><code>datetime.date | datetime.datetime</code></td>
<td>union</td>
</tr>
<tr>
<td>Union Enum Int</td>
<td><code>union_enum_int</code></td>
<td><code>enum.IntEnum | int</code></td>
<td><code>enum.IntEnum | int</code></td>
<td>union</td>
</tr>
<tr>
<td>Union Float Int</td>
<td><code>union_float_int</code></td>
<td><code>float | int</code></td>
<td><code>float | int</code></td>
<td>union</td>
</tr>
<tr>
<td>Union List</td>
<td><code>union_list</code></td>
<td><code>list[int] | list[str]</code></td>
<td><code>list[int] | list[str]</code></td>
<td>union</td>
</tr>
<tr>
<td>Union Literal Int</td>
<td><code>union_literal_int</code></td>
<td><code>typing.Literal[1, 2] | int</code></td>
<td><code>typing.Literal[1, 2] | int</code></td>
<td>union</td>
</tr>
<tr>
<td>Union Models</td>
<td><code>union_models</code></td>
<td><code>pydantic.BaseModel | dataclasses.dataclass</code></td>
<td><code>pydantic.BaseModel | dataclasses.dataclass</code></td>
<td>union</td>
</tr>
<tr>
<td>Union Optional</td>
<td><code>union_optional</code></td>
<td><code>int | str | None</code></td>
<td><code>int | str</code></td>
<td>union</td>
</tr>
<tr>
<td>Union Secret</td>
<td><code>union_secret</code></td>
<td><code>pydantic.types.SecretStr | str</code></td>
<td><code>pydantic.types.SecretStr | str</code></td>
<td>union</td>
</tr>
<tr>
<td>Union Wrapped</td>
<td><code>union_wrapped</code></td>
<td><code>typing.Annotated[int | float | None, &#x27;choices&#x27;]</code></td>
<td><code>int | float</code></td>
<td>union</td>
</tr>
<tr>
<td>UUID</td>
<td><code>uuid_value</code></td>
<td><code>uuid.UUID</code></td>
<td><code>uuid.UUID</code></td>
<td>serialized str</td>
</tr>
</tbody>
</table>
</div>

<!-- markdownlint-enable MD033 -->
