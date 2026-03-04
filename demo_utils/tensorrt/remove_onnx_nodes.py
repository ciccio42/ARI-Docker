import onnx

fname = "/workspace/models/pepper_models/video/face_analysis/resnet50_mtn_verA.onnx.old"
out = "/workspace/models/pepper_models/video/face_analysis/resnet50_mtn_verA_test.onnx"
node_names_to_del = [
    "lamba_l2_norm",
    "lamba_l2_norm/l2_normalize",
    "lamba_l2_norm/l2_normalize/Rsqrt__1308",
    "lamba_l2_norm/l2_normalize/Rsqrt",
    "Max__1305",
    "lamba_l2_norm/l2_normalize/Sum",
    "lamba_l2_norm/l2_normalize/Square"
]

model = onnx.load(fname)

for i in range(100):
    output_iterator = iter(model.graph.output)

    for node in output_iterator:
        if node.name in node_names_to_del:
            model.graph.output.remove(node)

    node_iterator = iter(model.graph.node)
    for node in node_iterator:
        if node.name in node_names_to_del:
            model.graph.node.remove(node)

print(model.graph.output)
onnx.save(model, out)