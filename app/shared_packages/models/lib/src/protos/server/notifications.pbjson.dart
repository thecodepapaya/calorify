// This is a generated file - do not edit.
//
// Generated from protos/server/notifications.proto.

// @dart = 3.3

// ignore_for_file: annotate_overrides, camel_case_types, comment_references
// ignore_for_file: constant_identifier_names
// ignore_for_file: curly_braces_in_flow_control_structures
// ignore_for_file: deprecated_member_use_from_same_package, library_prefixes
// ignore_for_file: non_constant_identifier_names, prefer_relative_imports
// ignore_for_file: unused_import

import 'dart:convert' as $convert;
import 'dart:core' as $core;
import 'dart:typed_data' as $typed_data;

@$core.Deprecated('Use deviceTypeDescriptor instead')
const DeviceType$json = {
  '1': 'DeviceType',
  '2': [
    {'1': 'DEVICE_UNKNOWN', '2': 0},
    {'1': 'DEVICE_ANDROID', '2': 1},
    {'1': 'DEVICE_IOS', '2': 2},
    {'1': 'DEVICE_WEB', '2': 3},
  ],
};

/// Descriptor for `DeviceType`. Decode as a `google.protobuf.EnumDescriptorProto`.
final $typed_data.Uint8List deviceTypeDescriptor = $convert.base64Decode(
    'CgpEZXZpY2VUeXBlEhIKDkRFVklDRV9VTktOT1dOEAASEgoOREVWSUNFX0FORFJPSUQQARIOCg'
    'pERVZJQ0VfSU9TEAISDgoKREVWSUNFX1dFQhAD');

@$core.Deprecated('Use fcmDescriptor instead')
const Fcm$json = {
  '1': 'Fcm',
  '2': [
    {'1': 'token', '3': 1, '4': 1, '5': 9, '10': 'token'},
    {
      '1': 'device_type',
      '3': 2,
      '4': 1,
      '5': 14,
      '6': '.server.DeviceType',
      '9': 0,
      '10': 'deviceType',
      '17': true
    },
  ],
  '8': [
    {'1': '_device_type'},
  ],
};

/// Descriptor for `Fcm`. Decode as a `google.protobuf.DescriptorProto`.
final $typed_data.Uint8List fcmDescriptor = $convert.base64Decode(
    'CgNGY20SFAoFdG9rZW4YASABKAlSBXRva2VuEjgKC2RldmljZV90eXBlGAIgASgOMhIuc2Vydm'
    'VyLkRldmljZVR5cGVIAFIKZGV2aWNlVHlwZYgBAUIOCgxfZGV2aWNlX3R5cGU=');
