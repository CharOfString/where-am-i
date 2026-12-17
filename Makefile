OCAMLOPT = ocamlopt
TARGET   = build/whereami
SRC      = src/main.ml

.PHONY: all run clean

all: $(TARGET)

$(TARGET): $(SRC)
	@mkdir -p build
	$(OCAMLOPT) -o $@ $<

run: $(TARGET)
	./$(TARGET)

clean:
	rm -rf build/*
	rm -rf src/*.cmi
	rm -rf src/*.cmx
	rm -rf src/*.cmo
	rm -rf src/*.o
